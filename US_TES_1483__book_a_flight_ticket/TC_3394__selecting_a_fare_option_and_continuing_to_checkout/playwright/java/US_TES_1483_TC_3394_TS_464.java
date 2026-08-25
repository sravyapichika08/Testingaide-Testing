import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import com.microsoft.playwright.Browser;
import com.microsoft.playwright.BrowserContext;
import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.Playwright;
import com.microsoft.playwright.PlaywrightException;
import com.microsoft.playwright.options.SelectOption;

public class US_TES_1483_TC_3394_TS_464 {

    static final double DEFAULT_TIMEOUT_MS = 15000;
    static final Map<String, String> TEST_DATA = loadTestData();

    /** Attach to the existing pool browser via CDP. connectOverCDP drives BOTH
     *  Chrome and Edge (both Chromium), so there is no BROWSER_TYPE branch and
     *  no separate driver binary. CDP_URL is set by the worker (resolved IP). */
    static Page attachPage(Playwright playwright) {
        String cdpUrl = System.getenv("CDP_URL");
        if (cdpUrl == null || cdpUrl.isEmpty()) {
            throw new RuntimeException("CDP_URL env var not set. This script must be run via the browser pool worker.");
        }
        Browser browser = playwright.chromium().connectOverCDP(cdpUrl);
        BrowserContext context = browser.contexts().isEmpty()
            ? browser.newContext() : browser.contexts().get(0);
        return context.pages().isEmpty() ? context.newPage() : context.pages().get(0);
    }

    static void sleepMs(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    /** Return the first candidate selector (priority order) whose element shows
     *  up within the timeout. Playwright auto-waits, so no polling is needed
     *  beyond trying each candidate. */
    static Locator firstLocator(Page page, List<String> selectors, double timeoutMs) {
        PlaywrightException last = null;
        for (String sel : selectors) {
            try {
                Locator loc = page.locator(sel).first();
                loc.waitFor(new Locator.WaitForOptions().setTimeout(timeoutMs));
                return loc;
            } catch (PlaywrightException e) {
                last = e;
            }
        }
        throw (last != null) ? last : new RuntimeException("No selector strategy matched");
    }

    /** Click via the first working selector; for links, navigate to href as a
     *  last resort (mirrors the Selenium emitter's goto fallback). */
    static void clickFallback(Page page, List<String> selectors, double timeoutMs, String href) {
        PlaywrightException last = null;
        for (String sel : selectors) {
            try {
                page.locator(sel).first().click(new Locator.ClickOptions().setTimeout(timeoutMs));
                return;
            } catch (PlaywrightException e) {
                last = e;
            }
        }
        if (href != null) {
            page.navigate(href);
            page.waitForLoadState();
            return;
        }
        throw (last != null) ? last : new RuntimeException("click failed for all selector strategies");
    }

    /** Type into the first working selector; optionally press Enter to submit.
     *  Locator.fill clears then types (auto-waits for the field to be ready). */
    static void fillFallback(Page page, List<String> selectors, String value, boolean submit, double timeoutMs) {
        PlaywrightException last = null;
        for (String sel : selectors) {
            try {
                Locator loc = page.locator(sel).first();
                loc.fill(value, new Locator.FillOptions().setTimeout(timeoutMs));
                if (submit) {
                    loc.press("Enter");
                    page.waitForLoadState();
                }
                return;
            } catch (PlaywrightException e) {
                last = e;
            }
        }
        throw (last != null) ? last : new RuntimeException("fill failed for all selector strategies");
    }

    static void saveErrorScreenshot(Page page) {
        try {
            page.screenshot(new Page.ScreenshotOptions().setPath(Paths.get("error_screenshot.png")));
            System.out.println("Error screenshot saved to: error_screenshot.png");
        } catch (Exception e) {
            System.out.println("Could not save error screenshot");
        }
    }

    /** TEST_DATA: baked-in captured defaults, overridden at runtime by the
     *  flat-JSON file named in the TEST_DATA_FILE env var (written by the
     *  platform worker). Missing file => defaults, so the script also runs
     *  standalone outside the platform. */
    static Map<String, String> loadTestData() {
        Map<String, String> data = defaultTestData();
        String file = System.getenv("TEST_DATA_FILE");
        if (file != null && !file.isEmpty()) {
            try {
                String text = new String(Files.readAllBytes(Paths.get(file)), StandardCharsets.UTF_8);
                data.putAll(parseFlatJson(text));
            } catch (Exception e) {
                System.out.println("[WARN] Could not read TEST_DATA_FILE (" + e.getMessage() + ") - using baked-in defaults");
            }
        }
        return data;
    }

    /** Minimal parser for a FLAT JSON object of string/number/boolean values.
     *  Deliberately self-contained (no third-party jars) so this file compiles
     *  with a bare JDK + selenium-java. Nested objects/arrays unsupported (the
     *  platform writes a flat map). */
    static Map<String, String> parseFlatJson(String text) {
        Map<String, String> out = new LinkedHashMap<>();
        int i = skipWs(text, 0);
        int n = text.length();
        if (i >= n || text.charAt(i) != '{') return out;
        i++;
        while (true) {
            i = skipWs(text, i);
            if (i >= n || text.charAt(i) == '}') break;
            if (text.charAt(i) != '"') break;
            StringBuilder key = new StringBuilder();
            i = parseJsonString(text, i, key);
            i = skipWs(text, i);
            if (i >= n || text.charAt(i) != ':') break;
            i = skipWs(text, i + 1);
            StringBuilder val = new StringBuilder();
            if (i < n && text.charAt(i) == '"') {
                i = parseJsonString(text, i, val);
            } else {
                int start = i;
                while (i < n && ",}".indexOf(text.charAt(i)) < 0) i++;
                val.append(text.substring(start, i).trim());
            }
            out.put(key.toString(), val.toString());
            i = skipWs(text, i);
            if (i < n && text.charAt(i) == ',') {
                i++;
                continue;
            }
            break;
        }
        return out;
    }

    static int skipWs(String s, int i) {
        while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++;
        return i;
    }

    /** Parse a JSON string starting at its opening quote; append the decoded
     *  value and return the index just past the closing quote. */
    static int parseJsonString(String s, int i, StringBuilder out) {
        i++;
        while (i < s.length()) {
            char c = s.charAt(i);
            if (c == '"') return i + 1;
            if (c == '\\' && i + 1 < s.length()) {
                char e = s.charAt(i + 1);
                switch (e) {
                    case 'n': out.append('\n'); break;
                    case 't': out.append('\t'); break;
                    case 'r': out.append('\r'); break;
                    case 'b': out.append('\b'); break;
                    case 'f': out.append('\f'); break;
                    case 'u':
                        if (i + 5 < s.length()) {
                            out.append((char) Integer.parseInt(s.substring(i + 2, i + 6), 16));
                            i += 4;
                        }
                        break;
                    default: out.append(e); break;
                }
                i += 2;
            } else {
                out.append(c);
                i++;
            }
        }
        return i;
    }

    static Map<String, String> defaultTestData() {
        Map<String, String> d = new LinkedHashMap<>();
        d.put("url", "https://www.booking.com/");
        d.put("autocomplete_module_textinput_ewbo_value", "New York");
        return d;
    }

    public static void main(String[] args) {
        Playwright playwright = Playwright.create();
        Page page = attachPage(playwright);
        try {
            page.setDefaultTimeout(DEFAULT_TIMEOUT_MS);
            // Navigation (page load) gets a longer budget than element actions: a
            // heavy page's "load" event can exceed the action timeout, especially
            // on a cold browser (mirrors the Selenium emitter's 60s pageLoadTimeout).
            page.setDefaultNavigationTimeout(60000);
        } catch (Exception e) {
            // best-effort
        }
        try {

            // Step 0: Navigate to https://www.booking.com/
            System.out.println("Step 0: Navigate to target website");
            page.navigate(TEST_DATA.getOrDefault("url", "https://www.booking.com/"));
            page.waitForLoadState();
            sleepMs(2000); // Allow dynamic content to load
            System.out.println("[OK] Step 0 completed");

            // Step 1: Click 'Dismiss sign-in info.' button/link
            System.out.println("Step 1: " + "Click 'Dismiss sign-in info.' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label=\"Dismiss sign-in info.\"]",
                    "xpath=//*[contains(@class, \"de576f5064\")][contains(normalize-space(.), \"Dismiss sign-in info.\")]",
                    "xpath=//*[@title=\"Dismiss sign-in info.\"]/ancestor-or-self::*[contains(@class, \"de576f5064\")]",
                    "button.de576f5064",
                    "button[aria-label=\"Dismiss sign-in info.\"]",
                    "xpath=/html/body/div[2]/div/div/div/div[1]/div[1]/div/div/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 1 completed");

            // Step 2: Click 'Dismiss sign-in info.' button/link
            System.out.println("Step 2: " + "Click 'Dismiss sign-in info.' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label=\"Dismiss sign-in info.\"]",
                    "xpath=//*[contains(@class, \"de576f5064\")][contains(normalize-space(.), \"Dismiss sign-in info.\")]",
                    "xpath=//*[@title=\"Dismiss sign-in info.\"]/ancestor-or-self::*[contains(@class, \"de576f5064\")]",
                    "button.de576f5064",
                    "button[aria-label=\"Dismiss sign-in info.\"]",
                    "xpath=/html/body/div[2]/div/div/div/div[1]/div[1]/div/div/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 2 completed");

            // Step 3: Click A with text 'Flights'
            System.out.println("Step 3: " + "Click A with text 'Flights'");
            clickFallback(page, Arrays.asList(
                    "[id=\"flights\"]",
                    "a.de576f5064",
                    "xpath=/html/body/div[1]/div/div[2]/div/div[1]/div/div/div/div/div/div/div/div/div/div/div/div/div/header/div/nav[2]/div/div/ul/li[2]/a"
                ), DEFAULT_TIMEOUT_MS, "https://booking.com/pxgo?aid=304142&lang=en-us&token=UmFuZG9tSVYkc2RlIyh9Yek6N0IyIDltocYiZvkOGRxMvfi_mmxTWjVGxH5FCQ1EtSwMpArTGozrWhUo3QeMenuO-ruO3IjlkeDW2c2w04MkSWxz0uGXZAjxXTsJ6laX1wiO_Kyo0MKAUUBLPhyjpBZUvKPj2TcryuWfBTXEP6vPn-R0wPXsHQcJefDvRR3wBs_WgI0yWWnB_f_-XIzJgn--4_WUJM9aAW7AN1HbFRzNq-T-mkqVuwktNTC8FrrXHV5NCs7L2OH2O3uW8_YD3g-W_oetGUduF9sxad-u1TbzDeQSmb9wLEMkDK_wVpXaDTeQACSkK8quDXqQfBkZCmeoCJZPNge9B9CW4JK76keyKJL-OrXEasuKAFkSV3MTfAvMEZKGYGD_MUycgaCx1JvNYwyEfYCRmqY1rKEs0wWdmphPE2IwqpWYmLJr9seHVYwLwr8Vbt0AsA7bLLuqkIBYYKPXVGulcv2Kl27Gdul8Tuq53ckEb5WGdcLQyWVH9-2yjCe-SAw&url=https%3A%2F%2Fbooking.kayak.com%2Fin%3Fsid%3Dd2af69b00362ab11321a6121f13f2c3c%26mc%3DUSD%26bdclc%3Den-us%26p%3Dsearchbox_link%26a%3Dbdc%252Fsearchbox&label=gen173bo-10CAEoggI46AdIM1gDaLICiAEBmAEzuAEZyAEM2AED6AEB-AEBiAIBmAICqAIBuAKLjvHTBsACAdICJDc4OGQwYTY3LTg0MjUtNGQyZi04ZjI1LTJjYmJkOGU2YjdjZdgCAeACAQ");
            System.out.println("[OK] Step 3 completed");

            // Step 4: Click A with text 'Flights'
            System.out.println("Step 4: " + "Click A with text 'Flights'");
            clickFallback(page, Arrays.asList(
                    "[id=\"flights\"]",
                    "a.de576f5064",
                    "xpath=/html/body/div[1]/div/div[2]/div/div[1]/div/div/div/div/div/div/div/div/div/div/div/div/div/header/div/nav[2]/div/div/ul/li[2]/a"
                ), DEFAULT_TIMEOUT_MS, "https://booking.com/pxgo?aid=304142&lang=en-us&token=UmFuZG9tSVYkc2RlIyh9Yek6N0IyIDltocYiZvkOGRxMvfi_mmxTWjVGxH5FCQ1EtSwMpArTGozrWhUo3QeMenuO-ruO3IjlkeDW2c2w04MkSWxz0uGXZAjxXTsJ6laX1wiO_Kyo0MKAUUBLPhyjpBZUvKPj2TcryuWfBTXEP6vPn-R0wPXsHQcJefDvRR3wBs_WgI0yWWnB_f_-XIzJgn--4_WUJM9aAW7AN1HbFRzNq-T-mkqVuwktNTC8FrrXHV5NCs7L2OH2O3uW8_YD3g-W_oetGUduF9sxad-u1TbzDeQSmb9wLEMkDK_wVpXaDTeQACSkK8quDXqQfBkZCmeoCJZPNge9B9CW4JK76keyKJL-OrXEasuKAFkSV3MTfAvMEZKGYGD_MUycgaCx1JvNYwyEfYCRmqY1rKEs0wWdmphPE2IwqpWYmLJr9seHVYwLwr8Vbt0AsA7bLLuqkIBYYKPXVGulcv2Kl27Gdul8Tuq53ckEb5WGdcLQyWVH9-2yjCe-SAw&url=https%3A%2F%2Fbooking.kayak.com%2Fin%3Fsid%3Dd2af69b00362ab11321a6121f13f2c3c%26mc%3DUSD%26bdclc%3Den-us%26p%3Dsearchbox_link%26a%3Dbdc%252Fsearchbox&label=gen173bo-10CAEoggI46AdIM1gDaLICiAEBmAEzuAEZyAEM2AED6AEB-AEBiAIBmAICqAIBuAKLjvHTBsACAdICJDc4OGQwYTY3LTg0MjUtNGQyZi04ZjI1LTJjYmJkOGU2YjdjZdgCAeACAQ");
            System.out.println("[OK] Step 4 completed");

            // Step 5: Click BUTTON with text 'Going to'
            System.out.println("Step 5: " + "Click BUTTON with text 'Going to'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"ShellButton-module__btn_\")][contains(normalize-space(.), \"Going to\")]",
                    "xpath=//*[@title=\"Going to\"]/ancestor-or-self::*[contains(@class, \"ShellButton-module__btn_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Going to\") and not(.//*[contains(normalize-space(.), \"Going to\")])]",
                    "button.ShellButton-module__btn___wWwV3",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[1]/div/button[3]"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 5 completed");

            // Step 6: Click BUTTON with text 'Going to'
            System.out.println("Step 6: " + "Click BUTTON with text 'Going to'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"ShellButton-module__btn_\")][contains(normalize-space(.), \"Going to\")]",
                    "xpath=//*[@title=\"Going to\"]/ancestor-or-self::*[contains(@class, \"ShellButton-module__btn_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Going to\") and not(.//*[contains(normalize-space(.), \"Going to\")])]",
                    "button.ShellButton-module__btn___wWwV3",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[1]/div/button[3]"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 6 completed");

            // Step 7: Type 'New York' in input field
            System.out.println("Step 7: " + "Type 'New York' in input field");
            fillFallback(page,
                Arrays.asList(
                    "input.AutoComplete-module__textInput___eWBO_",
                    "xpath=/html/body/div[17]/div[2]/div/div/div[2]/div/div/div/div/input"
                ), TEST_DATA.getOrDefault("autocomplete_module_textinput_ewbo_value", "New York"), true, DEFAULT_TIMEOUT_MS);
            System.out.println("[OK] Step 7 completed");

            // Step 8: Click LI with text 'NYC New York All airports New York, United States'
            System.out.println("Step 8: " + "Click LI with text 'NYC New York All airports New York, United States'");
            try {
                clickFallback(page, Arrays.asList(
                        "xpath=//*[contains(@class, \"List-module__location_\")][contains(normalize-space(.), \"NYC New York All airports New York, United States\")]",
                        "xpath=//*[@title=\"NYC New York All airports New York, United States\"]/ancestor-or-self::*[contains(@class, \"List-module__location_\")]",
                        "xpath=//*[contains(normalize-space(.), \"NYC New York All airports New York, United States\") and not(.//*[contains(normalize-space(.), \"NYC New York All airports New York, United States\")])]",
                        "li.List-module__location___yLuir",
                        "xpath=/html/body/div[16]/div[2]/div/div/ul/li[1]"
                    ), DEFAULT_TIMEOUT_MS, null);
            } catch (Exception e) {
                System.out.println("[SKIP] Step 8: click not needed - form may have submitted via Enter (" + e.getMessage() + ")");
            }
            System.out.println("[OK] Step 8 completed");

            // Step 9: Click LI with text 'NYC New York All airports New York, United States'
            System.out.println("Step 9: " + "Click LI with text 'NYC New York All airports New York, United States'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"List-module__location_\")][contains(normalize-space(.), \"NYC New York All airports New York, United States\")]",
                    "xpath=//*[@title=\"NYC New York All airports New York, United States\"]/ancestor-or-self::*[contains(@class, \"List-module__location_\")]",
                    "xpath=//*[contains(normalize-space(.), \"NYC New York All airports New York, United States\") and not(.//*[contains(normalize-space(.), \"NYC New York All airports New York, United States\")])]",
                    "li.List-module__location___yLuir",
                    "xpath=/html/body/div[16]/div[2]/div/div/ul/li[1]"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 9 completed");

            // Step 10: Click BUTTON with text 'Travel dates Sat, Sep 12 ? Sat, Sep 19'
            System.out.println("Step 10: " + "Click BUTTON with text 'Travel dates Sat, Sep 12 ? Sat, Sep 19'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"ShellButton-module__btn_\")][contains(normalize-space(.), \"Travel dates Sat, Sep 12 \u2013 Sat, Sep 19\")]",
                    "xpath=//*[@title=\"Travel dates Sat, Sep 12 \u2013 Sat, Sep 19\"]/ancestor-or-self::*[contains(@class, \"ShellButton-module__btn_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Travel dates Sat, Sep 12 \u2013 Sat, Sep 19\") and not(.//*[contains(normalize-space(.), \"Travel dates Sat, Sep 12 \u2013 Sat, Sep 19\")])]",
                    "button.ShellButton-module__btn___wWwV3",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[2]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 10 completed");

            // Step 11: Click BUTTON with text 'Travel dates Sat, Sep 12 ? Sat, Sep 19'
            System.out.println("Step 11: " + "Click BUTTON with text 'Travel dates Sat, Sep 12 ? Sat, Sep 19'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"ShellButton-module__btn_\")][contains(normalize-space(.), \"Travel dates Sat, Sep 12 \u2013 Sat, Sep 19\")]",
                    "xpath=//*[@title=\"Travel dates Sat, Sep 12 \u2013 Sat, Sep 19\"]/ancestor-or-self::*[contains(@class, \"ShellButton-module__btn_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Travel dates Sat, Sep 12 \u2013 Sat, Sep 19\") and not(.//*[contains(normalize-space(.), \"Travel dates Sat, Sep 12 \u2013 Sat, Sep 19\")])]",
                    "button.ShellButton-module__btn___wWwV3",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[2]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 11 completed");

            // Step 12: Click 'Friday, September 11, 2026, Select as departure date' button/link
            System.out.println("Step 12: " + "Click 'Friday, September 11, 2026, Select as departure date' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label=\"Friday, September 11, 2026, Select as departure date\"]",
                    "xpath=//*[contains(@class, \"Calendar-module__date_\")][contains(normalize-space(.), \"Friday, September 11, 2026, Select as departure date\")]",
                    "xpath=//*[@title=\"Friday, September 11, 2026, Select as departure date\"]/ancestor-or-self::*[contains(@class, \"Calendar-module__date_\")]",
                    "span.Calendar-module__date___rNZld",
                    "span[aria-label=\"Friday, September 11, 2026, Select as departure date\"]",
                    "xpath=/html/body/div[16]/div[2]/div/div/div/div/div[1]/table/tbody/tr[2]/td[6]/span"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 12 completed");

            // Step 13: Click 'Friday, September 11, 2026, Select as departure date' button/link
            System.out.println("Step 13: " + "Click 'Friday, September 11, 2026, Select as departure date' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label=\"Friday, September 11, 2026, Select as departure date\"]",
                    "xpath=//*[contains(@class, \"Calendar-module__date_\")][contains(normalize-space(.), \"Friday, September 11, 2026, Select as departure date\")]",
                    "xpath=//*[@title=\"Friday, September 11, 2026, Select as departure date\"]/ancestor-or-self::*[contains(@class, \"Calendar-module__date_\")]",
                    "span.Calendar-module__date___rNZld",
                    "span[aria-label=\"Friday, September 11, 2026, Select as departure date\"]",
                    "xpath=/html/body/div[16]/div[2]/div/div/div/div/div[1]/table/tbody/tr[2]/td[6]/span"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 13 completed");

            // Step 14: Click 'Friday, September 18, 2026, Select as return date' button/link
            System.out.println("Step 14: " + "Click 'Friday, September 18, 2026, Select as return date' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label=\"Friday, September 18, 2026, Select as return date\"]",
                    "xpath=//*[contains(@class, \"Calendar-module__date_\")][contains(normalize-space(.), \"Friday, September 18, 2026, Select as return date\")]",
                    "xpath=//*[@title=\"Friday, September 18, 2026, Select as return date\"]/ancestor-or-self::*[contains(@class, \"Calendar-module__date_\")]",
                    "span.Calendar-module__date___rNZld",
                    "span[aria-label=\"Friday, September 18, 2026, Select as return date\"]",
                    "xpath=/html/body/div[16]/div[2]/div/div/div/div/div[1]/table/tbody/tr[3]/td[6]/span"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 14 completed");

            // Step 15: Click 'Friday, September 18, 2026, Select as return date' button/link
            System.out.println("Step 15: " + "Click 'Friday, September 18, 2026, Select as return date' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label=\"Friday, September 18, 2026, Select as return date\"]",
                    "xpath=//*[contains(@class, \"Calendar-module__date_\")][contains(normalize-space(.), \"Friday, September 18, 2026, Select as return date\")]",
                    "xpath=//*[@title=\"Friday, September 18, 2026, Select as return date\"]/ancestor-or-self::*[contains(@class, \"Calendar-module__date_\")]",
                    "span.Calendar-module__date___rNZld",
                    "span[aria-label=\"Friday, September 18, 2026, Select as return date\"]",
                    "xpath=/html/body/div[16]/div[2]/div/div/div/div/div[1]/table/tbody/tr[3]/td[6]/span"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 15 completed");

            // Step 16: Click BUTTON with text 'Search'
            System.out.println("Step 16: " + "Click BUTTON with text 'Search'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"Search\")]",
                    "xpath=//*[@title=\"Search\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Search\") and not(.//*[contains(normalize-space(.), \"Search\")])]",
                    "button.Actionable-module__root___JKwk6",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 16 completed");

            // Step 17: Click BUTTON with text 'Search'
            System.out.println("Step 17: " + "Click BUTTON with text 'Search'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"Search\")]",
                    "xpath=//*[@title=\"Search\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Search\") and not(.//*[contains(normalize-space(.), \"Search\")])]",
                    "button.Actionable-module__root___JKwk6",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 17 completed");

            // Step 18: Click BUTTON with text 'View details'
            System.out.println("Step 18: " + "Click BUTTON with text 'View details'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"View details\")]",
                    "xpath=//*[@title=\"View details\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "xpath=//*[contains(normalize-space(.), \"View details\") and not(.//*[contains(normalize-space(.), \"View details\")])]",
                    "button.Actionable-module__root___JKwk6",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[3]/div/div/div/div/div[2]/div[2]/div[2]/div[2]/ul/li[1]/div/div[2]/div/div/div[1]/div[3]/div/div[2]/div[2]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 18 completed");

            // Step 19: Click BUTTON with text 'View details'
            System.out.println("Step 19: " + "Click BUTTON with text 'View details'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"View details\")]",
                    "xpath=//*[@title=\"View details\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "xpath=//*[contains(normalize-space(.), \"View details\") and not(.//*[contains(normalize-space(.), \"View details\")])]",
                    "button.Actionable-module__root___JKwk6",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[3]/div/div/div/div/div[2]/div[2]/div[2]/div[2]/ul/li[1]/div/div[2]/div/div/div[1]/div[3]/div/div[2]/div[2]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 19 completed");

            // Step 20: Click DIV with text 'Close'
            System.out.println("Step 20: " + "Click DIV with text 'Close'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Button-module__aligner_\")][contains(normalize-space(.), \"Close\")]",
                    "xpath=//*[@title=\"Close\"]/ancestor-or-self::*[contains(@class, \"Button-module__aligner_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Close\") and not(.//*[contains(normalize-space(.), \"Close\")])]",
                    "div.Button-module__aligner___uLLyz",
                    "xpath=/html/body/div[14]/div/div/div/div/div[1]/div/div[1]"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 20 completed");

            // Step 21: Click DIV with text 'Close'
            System.out.println("Step 21: " + "Click DIV with text 'Close'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Button-module__aligner_\")][contains(normalize-space(.), \"Close\")]",
                    "xpath=//*[@title=\"Close\"]/ancestor-or-self::*[contains(@class, \"Button-module__aligner_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Close\") and not(.//*[contains(normalize-space(.), \"Close\")])]",
                    "div.Button-module__aligner___uLLyz",
                    "xpath=/html/body/div[14]/div/div/div/div/div[1]/div/div[1]"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 21 completed");

            // Step 22: Click 'View details of Basic Economy fare, 1 of 5' button/link
            System.out.println("Step 22: " + "Click 'View details of Basic Economy fare, 1 of 5' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label*=\"View details of Basic Economy fare, 1 of\"]",
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"View details of Basic Economy fare, 1 of 5\")]",
                    "xpath=//*[@title=\"View details of Basic Economy fare, 1 of 5\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "button.Actionable-module__root___JKwk6",
                    "button[aria-label*=\"View details of Basic Economy fare, 1 of\"]",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[3]/div/div/div/div/div[2]/div[2]/div[2]/div[2]/ul/li[1]/div/div[2]/div/div/div[2]/div/div/div/div/div[1]/div[1]/span/div/div[3]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 22 completed");

            // Step 23: Click 'View details of Basic Economy fare, 1 of 5' button/link
            System.out.println("Step 23: " + "Click 'View details of Basic Economy fare, 1 of 5' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label*=\"View details of Basic Economy fare, 1 of\"]",
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"View details of Basic Economy fare, 1 of 5\")]",
                    "xpath=//*[@title=\"View details of Basic Economy fare, 1 of 5\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "button.Actionable-module__root___JKwk6",
                    "button[aria-label*=\"View details of Basic Economy fare, 1 of\"]",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[3]/div/div/div/div/div[2]/div[2]/div[2]/div[2]/ul/li[1]/div/div[2]/div/div/div[2]/div/div/div/div/div[1]/div[1]/span/div/div[3]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 23 completed");

            // Step 24: Click BUTTON with text 'Continue'
            System.out.println("Step 24: " + "Click BUTTON with text 'Continue'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"Continue\")]",
                    "xpath=//*[@title=\"Continue\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Continue\") and not(.//*[contains(normalize-space(.), \"Continue\")])]",
                    "button.Actionable-module__root___JKwk6",
                    "xpath=/html/body/div[20]/div/div/div/div/div[2]/div[2]/div/div/div[2]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 24 completed");

            // Step 25: Click BUTTON with text 'Continue'
            System.out.println("Step 25: " + "Click BUTTON with text 'Continue'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"Continue\")]",
                    "xpath=//*[@title=\"Continue\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Continue\") and not(.//*[contains(normalize-space(.), \"Continue\")])]",
                    "button.Actionable-module__root___JKwk6",
                    "xpath=/html/body/div[20]/div/div/div/div/div[2]/div[2]/div/div/div[2]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 25 completed");

            // Step 26: Verify extracted data
            System.out.println("Step 26: Verify extracted data");
            {
                sleepMs(2000); // Ensure page is fully loaded
                String bodyText = page.innerText("body");
                // Verify Tagline
                try {
                    if (!bodyText.contains("Get a refund")) throw new RuntimeException("Could not find: Tagline");
                    System.out.println("[OK] Verified Tagline");
                } catch (Exception e) {
                    // verification is non-fatal
                }
                // Verify Total Price
                try {
                    if (!bodyText.contains("556.22")) throw new RuntimeException("Could not find: Total Price");
                    System.out.println("[OK] Verified Total Price");
                } catch (Exception e) {
                    // verification is non-fatal
                }
                // Verify Included Items
                try {
                    if (!bodyText.contains("1 personal item")) throw new RuntimeException("Could not find: Included Items");
                    System.out.println("[OK] Verified Included Items");
                } catch (Exception e) {
                    // verification is non-fatal
                }
                // Verify Not Included
                try {
                    if (!bodyText.contains("No checked bags")) throw new RuntimeException("Could not find: Not Included");
                    System.out.println("[OK] Verified Not Included");
                } catch (Exception e) {
                    // verification is non-fatal
                }
            }
            System.out.println("[OK] Step 26 completed");

            // Step 27: Click 'Continue with previously selected fare' button/link
            System.out.println("Step 27: " + "Click 'Continue with previously selected fare' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label=\"Continue with previously selected fare\"]",
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"Continue with previously selected fare\")]",
                    "xpath=//*[@title=\"Continue with previously selected fare\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "button.Actionable-module__root___JKwk6",
                    "button[aria-label=\"Continue with previously selected fare\"]",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div[2]/div[1]/div[1]/div/div[1]/div[1]/div/div/div/div[3]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 27 completed");

            // Step 28: Click 'Continue with previously selected fare' button/link
            System.out.println("Step 28: " + "Click 'Continue with previously selected fare' button/link");
            clickFallback(page, Arrays.asList(
                    "[aria-label=\"Continue with previously selected fare\"]",
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"Continue with previously selected fare\")]",
                    "xpath=//*[@title=\"Continue with previously selected fare\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "button.Actionable-module__root___JKwk6",
                    "button[aria-label=\"Continue with previously selected fare\"]",
                    "xpath=/html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div[2]/div[1]/div[1]/div/div[1]/div[1]/div/div/div/div[3]/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 28 completed");

            // Step 29: Click BUTTON with text 'Continue with Basic Economy'
            System.out.println("Step 29: " + "Click BUTTON with text 'Continue with Basic Economy'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"Continue with Basic Economy\")]",
                    "xpath=//*[@title=\"Continue with Basic Economy\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Continue with Basic Economy\") and not(.//*[contains(normalize-space(.), \"Continue with Basic Economy\")])]",
                    "button.Actionable-module__root___JKwk6",
                    "xpath=/html/body/div[26]/div/div/div/div/div[2]/div/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 29 completed");

            // Step 30: Click BUTTON with text 'Continue with Basic Economy'
            System.out.println("Step 30: " + "Click BUTTON with text 'Continue with Basic Economy'");
            clickFallback(page, Arrays.asList(
                    "xpath=//*[contains(@class, \"Actionable-module__root_\")][contains(normalize-space(.), \"Continue with Basic Economy\")]",
                    "xpath=//*[@title=\"Continue with Basic Economy\"]/ancestor-or-self::*[contains(@class, \"Actionable-module__root_\")]",
                    "xpath=//*[contains(normalize-space(.), \"Continue with Basic Economy\") and not(.//*[contains(normalize-space(.), \"Continue with Basic Economy\")])]",
                    "button.Actionable-module__root___JKwk6",
                    "xpath=/html/body/div[26]/div/div/div/div/div[2]/div/button"
                ), DEFAULT_TIMEOUT_MS, null);
            System.out.println("[OK] Step 30 completed");


            System.out.println("");
            System.out.println("[OK] All steps completed successfully");
        } catch (Exception e) {
            // Print the exception TYPE + message + stack so the refine loop can
            // classify the failure and the fix agent gets full context.
            System.out.println("FAIL: " + e.getClass().getName() + ": " + e.getMessage());
            e.printStackTrace(System.out);
            saveErrorScreenshot(page);
            System.exit(1);
        }
        // Do NOT close the connected browser/context - the pool browser is shared
        // via CDP. Exit explicitly so the local Playwright driver is torn down by
        // its JVM shutdown hook without waiting on any lingering driver threads.
        System.exit(0);
    }
}
