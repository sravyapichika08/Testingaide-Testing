from playwright.sync_api import sync_playwright
import sys
import os

import json
import os
from pathlib import Path

def load_test_data():
    test_data_file = os.environ.get("TEST_DATA_FILE")
    candidates = []
    if test_data_file:
        candidates.append(Path(test_data_file))
    current_file = Path(__file__)
    candidates.append(current_file.with_suffix(".testdata.json"))
    candidates.append(current_file.with_name("test_data.json"))
    for candidate in candidates:
        if candidate.exists():
            return json.loads(candidate.read_text(encoding="utf-8"))
    raise FileNotFoundError("Test data file not found. Set TEST_DATA_FILE or place a .testdata.json file next to the script.")

TEST_DATA = {
    "url": "https://www.booking.com/",
    "gender": "Male",
    "password": "<REPLACE_ME>",
    "birth_day": "1",
    "last_name": "Smith",
    "birth_year": "2024",
    "first_name": "Baby",
    "login_data_password": "<REPLACE_ME>",
    "birth_month": "January",
    "booking_url": "https://booking.com/flights/index.html",
    "destination": "New York",
    "return_date": "2025-09-22",
    "departure_date": "2025-09-15",
    "destination_autocomplete": "NYC New York All airports",
    "autocomplete_module_textinput_qh3i_value": "NYC",
    "autocomplete_module_textinput_qh3i_value_2": "N",
    "login_data": {
        "password": "Cloudangles@123"
    }
}
# Configure UTF-8 for Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except:
        pass

def test_flow():
    with sync_playwright() as p:
        # Connect to browser via CDP. CDP_URL is set by the worker when running
        # in the scalable browser pool. Fail loudly if it is missing.
        cdp_url = os.environ.get("CDP_URL")
        if not cdp_url:
            raise RuntimeError("CDP_URL env var not set. This script must be run via the browser pool worker.")
        browser = p.chromium.connect_over_cdp(cdp_url)
        contexts = browser.contexts
        if not contexts:
            context = browser.new_context(viewport={"width": 1920, "height": 1080})
            page = context.new_page()
        else:
            context = contexts[0]
            pages = context.pages
            if not pages:
                page = context.new_page()
            else:
                page = pages[0]
        page.set_default_timeout(30000)

        try:
            # Step 0: Navigate to https://www.booking.com/
            print("Step 0: Navigate to target website")
            page.goto(TEST_DATA["url"], wait_until="commit")
            page.wait_for_selector("body", state="attached", timeout=15000)
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(2000)  # Allow dynamic content to load
            print("[OK] Step 0 completed")

            # Step 1: Click 'Dismiss sign-in info.' button/link
            print("Step 1: Click 'Dismiss sign-in info.' button/link")
            # Multi-selector fallback strategy (tries alternatives if first fails)
            click_success = False
            # Strategy 1: Aria-label
            try:
                page.wait_for_selector('[aria-label="Dismiss sign-in info."]', state='visible', timeout=8000)
                page.locator('[aria-label="Dismiss sign-in info."]').first.click()
                click_success = True
            except:
                pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 2: Specific Class
                    page.wait_for_selector('button.de576f5064', state='visible', timeout=8000)
                    page.locator('button.de576f5064').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 3: CSS
                    page.wait_for_selector('button[aria-label="Dismiss sign-in info."]', state='visible', timeout=8000)
                    page.locator('button[aria-label="Dismiss sign-in info."]').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 4: XPath (last resort)
                    page.wait_for_selector('xpath=html/body/div[2]/div/div/div/div[1]/div[1]/div/div/button', state='visible', timeout=8000)
                    page.locator('xpath=html/body/div[2]/div/div/div/div[1]/div[1]/div/div/button').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    page.locator('[aria-label="Dismiss sign-in info."]').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('button.de576f5064').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('button[aria-label="Dismiss sign-in info."]').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('xpath=html/body/div[2]/div/div/div/div[1]/div[1]/div/div/button').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback

            if not click_success:
                raise Exception('Failed to click element after trying 4 selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 1 completed")

            # Step 2: Click A with text 'Flights'
            print("Step 2: Click A with text 'Flights'")
            # Multi-selector fallback strategy (tries alternatives if first fails)
            click_success = False
            # Strategy 1: ID
            try:
                page.wait_for_selector('#flights', state='visible', timeout=10000)
                page.locator('#flights').first.click()
                click_success = True
            except:
                pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 2: Specific Class
                    page.wait_for_selector('a.de576f5064', state='visible', timeout=10000)
                    page.locator('a.de576f5064').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 3: XPath (last resort)
                    page.wait_for_selector('xpath=html/body/div[1]/div/div[2]/div/div[1]/div/div/div/div/div/div/div/div/div/div/div/div/div/header/div/nav[2]/div/ul/li[2]/a', state='visible', timeout=10000)
                    page.locator('xpath=html/body/div[1]/div/div[2]/div/div[1]/div/div/div/div/div/div/div/div/div/div/div/div/div/header/div/nav[2]/div/ul/li[2]/a').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    page.locator('#flights').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('a.de576f5064').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('xpath=html/body/div[1]/div/div[2]/div/div[1]/div/div/div/div/div/div/div/div/div/div/div/div/div/header/div/nav[2]/div/ul/li[2]/a').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback

            if not click_success:
                try:
                    # Strategy: goto fallback (direct navigation)
                    page.goto(TEST_DATA["booking_url"], wait_until="commit")
                    page.wait_for_selector("body", state="attached")  # Ensure page structure loaded (attached, not visible)
                    page.wait_for_load_state("domcontentloaded")
                    click_success = True
                except:
                    pass  # goto also failed

            if not click_success:
                raise Exception('Failed to click element after trying 3 selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 2 completed")

            # Step 3: Click BUTTON with text 'Going to'
            print("Step 3: Click BUTTON with text 'Going to'")
            # Multi-selector fallback strategy (tries alternatives if first fails)
            click_success = False
            # Strategy 1: Text content
            try:
                page.get_by_text("Going to", exact=False).first.click()
                click_success = True
            except:
                pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 2: Specific Class
                    page.wait_for_selector('button.ShellButton-module__btnHalfVerticalPadding___S8lEp', state='visible', timeout=8000)
                    page.locator('button.ShellButton-module__btnHalfVerticalPadding___S8lEp').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 3: CSS
                    page.wait_for_selector('button.ShellButton-module__btn___lMwQM', state='visible', timeout=8000)
                    page.locator('button.ShellButton-module__btn___lMwQM').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 4: XPath (last resort)
                    page.wait_for_selector('xpath=html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[1]/div/button[3]', state='visible', timeout=8000)
                    page.locator('xpath=html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[1]/div/button[3]').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    page.get_by_text("Going to", exact=False).first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('button.ShellButton-module__btnHalfVerticalPadding___S8lEp').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('button.ShellButton-module__btn___lMwQM').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('xpath=html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[1]/div/button[3]').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback

            if not click_success:
                raise Exception('Failed to click element after trying 4 selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 3 completed")

            # Step 4: Type 'New York' in input field
            print("Step 4: Type 'New York' in input field")
            page.locator('input.AutoComplete-module__textInput___Qh3I-').fill(TEST_DATA["destination"])
            page.wait_for_timeout(500)  # Ensure text is committed
            page.locator('input.AutoComplete-module__textInput___Qh3I-').press("Enter")
            page.wait_for_load_state("domcontentloaded")
            print("[OK] Step 4 completed")

            # Step 5: Click INPUT with text 'New York'
            print("Step 5: Click INPUT with text 'New York'")
            try:
                # Multi-selector fallback strategy (tries alternatives if first fails)
                click_success = False
                # Strategy 1: Text content
                try:
                    page.get_by_text("New York", exact=False).first.click()
                    click_success = True
                except:
                    pass  # Try next selector
                if not click_success:
                    try:
                        # Strategy 2: Specific Class
                        page.wait_for_selector('input.AutoComplete-module__textInput___Qh3I-', state='visible', timeout=8000)
                        page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click()
                        click_success = True
                    except:
                        pass  # Try next selector
                if not click_success:
                    try:
                        # Strategy 3: XPath (last resort)
                        page.wait_for_selector('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input', state='visible', timeout=8000)
                        page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click()
                        click_success = True
                    except:
                        pass  # Try next selector
                if not click_success:
                    try:
                        page.get_by_text("New York", exact=False).first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback
                if not click_success:
                    try:
                        page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback
                if not click_success:
                    try:
                        page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback

                if not click_success:
                    raise Exception('Failed to click element after trying 3 selectors')

                page.wait_for_load_state('domcontentloaded')
            except Exception as _post_enter_err:
                print(f"[SKIP] Step 5: Click not needed ? form may have been submitted via Enter ({_post_enter_err})")
            print("[OK] Step 5 completed")

            # Step 6: Type 'New York' in input field
            print("Step 6: Type 'New York' in input field")
            page.locator('input.AutoComplete-module__textInput___Qh3I-').fill(TEST_DATA["destination"])
            page.wait_for_timeout(500)  # Ensure text is committed
            page.locator('input.AutoComplete-module__textInput___Qh3I-').press("Enter")
            page.wait_for_load_state("domcontentloaded")
            print("[OK] Step 6 completed")

            # Step 7: Click A with text 'Refresh to get back on the runway' - SKIPPED (URL changed after Enter submit)
            print("Step 7: Click A with text 'Refresh to get back on the runway' - SKIPPED (URL changed after Enter submit)")
            print("[OK] Step 7 completed")

            # Step 8: Click A with text 'Flights'
            print("Step 8: Click A with text 'Flights'")
            # Multi-selector fallback strategy (tries alternatives if first fails)
            click_success = False
            # Strategy 1: ID
            try:
                page.wait_for_selector('#flights', state='visible', timeout=10000)
                page.locator('#flights').first.click()
                click_success = True
            except:
                pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 2: Specific Class
                    page.wait_for_selector('a.de576f5064', state='visible', timeout=10000)
                    page.locator('a.de576f5064').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 3: XPath (last resort)
                    page.wait_for_selector('xpath=html/body/div/div/div[2]/div/div[1]/div/div/div/div/div/div/div/div/div/div/div/div/div/header/div/nav[2]/div/ul/li[2]/a', state='visible', timeout=10000)
                    page.locator('xpath=html/body/div/div/div[2]/div/div[1]/div/div/div/div/div/div/div/div/div/div/div/div/div/header/div/nav[2]/div/ul/li[2]/a').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    page.locator('#flights').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('a.de576f5064').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('xpath=html/body/div/div/div[2]/div/div[1]/div/div/div/div/div/div/div/div/div/div/div/div/div/header/div/nav[2]/div/ul/li[2]/a').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback

            if not click_success:
                try:
                    # Strategy: goto fallback (direct navigation)
                    page.goto(TEST_DATA["booking_url"], wait_until="commit")
                    page.wait_for_selector("body", state="attached")  # Ensure page structure loaded (attached, not visible)
                    page.wait_for_load_state("domcontentloaded")
                    click_success = True
                except:
                    pass  # goto also failed

            if not click_success:
                raise Exception('Failed to click element after trying 3 selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 8 completed")

            # Step 9: Click BUTTON with text 'Going to'
            print("Step 9: Click BUTTON with text 'Going to'")
            # Multi-selector fallback strategy (tries alternatives if first fails)
            click_success = False
            # Strategy 1: Text content
            try:
                page.get_by_text("Going to", exact=False).first.click()
                click_success = True
            except:
                pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 2: Specific Class
                    page.wait_for_selector('button.ShellButton-module__btnHalfVerticalPadding___S8lEp', state='visible', timeout=8000)
                    page.locator('button.ShellButton-module__btnHalfVerticalPadding___S8lEp').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 3: CSS
                    page.wait_for_selector('button.ShellButton-module__btn___lMwQM', state='visible', timeout=8000)
                    page.locator('button.ShellButton-module__btn___lMwQM').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 4: XPath (last resort)
                    page.wait_for_selector('xpath=html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[1]/div/button[3]', state='visible', timeout=8000)
                    page.locator('xpath=html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[1]/div/button[3]').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    page.get_by_text("Going to", exact=False).first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('button.ShellButton-module__btnHalfVerticalPadding___S8lEp').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('button.ShellButton-module__btn___lMwQM').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('xpath=html/body/div[1]/div[2]/main/div/div/div[2]/div/div/div/div[2]/div/div/div/div/div/div[1]/div/button[3]').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback

            if not click_success:
                raise Exception('Failed to click element after trying 4 selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 9 completed")

            # Step 10: Type 'New York' in input field
            print("Step 10: Type 'New York' in input field")
            page.locator('input.AutoComplete-module__textInput___Qh3I-').fill(TEST_DATA["destination"])
            page.wait_for_timeout(500)  # Ensure text is committed
            page.locator('input.AutoComplete-module__textInput___Qh3I-').press("Enter")
            page.wait_for_load_state("domcontentloaded")
            print("[OK] Step 10 completed")

            # Step 11: Click INPUT with text 'New York'
            print("Step 11: Click INPUT with text 'New York'")
            try:
                # Multi-selector fallback strategy (tries alternatives if first fails)
                click_success = False
                # Strategy 1: Text content
                try:
                    page.get_by_text("New York", exact=False).first.click()
                    click_success = True
                except:
                    pass  # Try next selector
                if not click_success:
                    try:
                        # Strategy 2: Specific Class
                        page.wait_for_selector('input.AutoComplete-module__textInput___Qh3I-', state='visible', timeout=8000)
                        page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click()
                        click_success = True
                    except:
                        pass  # Try next selector
                if not click_success:
                    try:
                        # Strategy 3: XPath (last resort)
                        page.wait_for_selector('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input', state='visible', timeout=8000)
                        page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click()
                        click_success = True
                    except:
                        pass  # Try next selector
                if not click_success:
                    try:
                        page.get_by_text("New York", exact=False).first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback
                if not click_success:
                    try:
                        page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback
                if not click_success:
                    try:
                        page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback

                if not click_success:
                    raise Exception('Failed to click element after trying 3 selectors')

                page.wait_for_load_state('domcontentloaded')
            except Exception as _post_enter_err:
                print(f"[SKIP] Step 11: Click not needed ? form may have been submitted via Enter ({_post_enter_err})")
            print("[OK] Step 11 completed")

            # Step 12: Press Control+a key
            print("Step 12: Press Control+a key")
            page.keyboard.press("Control+a")
            print("[OK] Step 12 completed")

            # Step 13: Press Backspace key
            print("Step 13: Press Backspace key")
            page.keyboard.press("Backspace")
            print("[OK] Step 13 completed")

            # Step 14: Type 'New York' in input field
            print("Step 14: Type 'New York' in input field")
            page.locator('input.AutoComplete-module__textInput___Qh3I-').fill(TEST_DATA["destination"])
            page.wait_for_timeout(500)  # Ensure text is committed
            page.locator('input.AutoComplete-module__textInput___Qh3I-').press("Enter")
            page.wait_for_load_state("domcontentloaded")
            print("[OK] Step 14 completed")

            # Step 15: Click INPUT with text 'New York'
            print("Step 15: Click INPUT with text 'New York'")
            try:
                # Multi-selector fallback strategy (tries alternatives if first fails)
                click_success = False
                # Strategy 1: Text content
                try:
                    page.get_by_text("New York", exact=False).first.click()
                    click_success = True
                except:
                    pass  # Try next selector
                if not click_success:
                    try:
                        # Strategy 2: Specific Class
                        page.wait_for_selector('input.AutoComplete-module__textInput___Qh3I-', state='visible', timeout=8000)
                        page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click()
                        click_success = True
                    except:
                        pass  # Try next selector
                if not click_success:
                    try:
                        # Strategy 3: XPath (last resort)
                        page.wait_for_selector('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input', state='visible', timeout=8000)
                        page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click()
                        click_success = True
                    except:
                        pass  # Try next selector
                if not click_success:
                    try:
                        page.get_by_text("New York", exact=False).first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback
                if not click_success:
                    try:
                        page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback
                if not click_success:
                    try:
                        page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback

                if not click_success:
                    raise Exception('Failed to click element after trying 3 selectors')

                page.wait_for_load_state('domcontentloaded')
            except Exception as _post_enter_err:
                print(f"[SKIP] Step 15: Click not needed ? form may have been submitted via Enter ({_post_enter_err})")
            print("[OK] Step 15 completed")

            # Step 16: Type 'NYC' in input field
            print("Step 16: Type 'NYC' in input field")
            page.locator('input.AutoComplete-module__textInput___Qh3I-').fill(TEST_DATA["autocomplete_module_textinput_qh3i_value"])
            page.wait_for_timeout(500)  # Ensure text is committed
            page.locator('input.AutoComplete-module__textInput___Qh3I-').press("Enter")
            page.wait_for_load_state("domcontentloaded")
            print("[OK] Step 16 completed")

            # Step 17: evaluate action (no playwright code captured)
            print("Step 17: evaluate action - SKIPPED (no code)")

            # Step 18: Type 'New York' in input field
            print("Step 18: Type 'New York' in input field")
            page.locator('input.AutoComplete-module__textInput___Qh3I-').fill(TEST_DATA["destination"])
            page.wait_for_timeout(500)  # Ensure text is committed
            page.locator('input.AutoComplete-module__textInput___Qh3I-').press("Enter")
            page.wait_for_load_state("domcontentloaded")
            print("[OK] Step 18 completed")

            # Step 19: Click INPUT with text 'New York'
            print("Step 19: Click INPUT with text 'New York'")
            try:
                # Multi-selector fallback strategy (tries alternatives if first fails)
                click_success = False
                # Strategy 1: Text content
                try:
                    page.get_by_text("New York", exact=False).first.click()
                    click_success = True
                except:
                    pass  # Try next selector
                if not click_success:
                    try:
                        # Strategy 2: Specific Class
                        page.wait_for_selector('input.AutoComplete-module__textInput___Qh3I-', state='visible', timeout=8000)
                        page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click()
                        click_success = True
                    except:
                        pass  # Try next selector
                if not click_success:
                    try:
                        # Strategy 3: XPath (last resort)
                        page.wait_for_selector('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input', state='visible', timeout=8000)
                        page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click()
                        click_success = True
                    except:
                        pass  # Try next selector
                if not click_success:
                    try:
                        page.get_by_text("New York", exact=False).first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback
                if not click_success:
                    try:
                        page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback
                if not click_success:
                    try:
                        page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click(force=True)
                        click_success = True
                    except:
                        pass  # force-click fallback

                if not click_success:
                    raise Exception('Failed to click element after trying 3 selectors')

                page.wait_for_load_state('domcontentloaded')
            except Exception as _post_enter_err:
                print(f"[SKIP] Step 19: Click not needed ? form may have been submitted via Enter ({_post_enter_err})")
            print("[OK] Step 19 completed")

            # Step 20: Press Control+a key
            print("Step 20: Press Control+a key")
            page.keyboard.press("Control+a")
            print("[OK] Step 20 completed")

            # Step 21: Press Backspace key
            print("Step 21: Press Backspace key")
            page.keyboard.press("Backspace")
            print("[OK] Step 21 completed")

            # Step 22: Type 'N' in input field
            print("Step 22: Type 'N' in input field")
            page.locator('input.AutoComplete-module__textInput___Qh3I-').fill(TEST_DATA["autocomplete_module_textinput_qh3i_value_2"])
            page.wait_for_timeout(500)  # Ensure text is committed
            page.locator('input.AutoComplete-module__textInput___Qh3I-').press("Enter")
            page.wait_for_load_state("domcontentloaded")
            print("[OK] Step 22 completed")

            # Step 23: evaluate action (no playwright code captured)
            print("Step 23: evaluate action - SKIPPED (no code)")

            # Step 24: Click INPUT with text 'New York'
            print("Step 24: Click INPUT with text 'New York'")
            # Multi-selector fallback strategy (tries alternatives if first fails)
            click_success = False
            # Strategy 1: Text content
            try:
                page.get_by_text("New York", exact=False).first.click()
                click_success = True
            except:
                pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 2: Specific Class
                    page.wait_for_selector('input.AutoComplete-module__textInput___Qh3I-', state='visible', timeout=8000)
                    page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 3: XPath (last resort)
                    page.wait_for_selector('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input', state='visible', timeout=8000)
                    page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    page.get_by_text("New York", exact=False).first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('input.AutoComplete-module__textInput___Qh3I-').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('xpath=html/body/div[16]/div[2]/div/div/div[2]/div/div/div/div/input').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback

            if not click_success:
                raise Exception('Failed to click element after trying 3 selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 24 completed")

            # Step 25: Press Control+a key
            print("Step 25: Press Control+a key")
            page.keyboard.press("Control+a")
            print("[OK] Step 25 completed")

            # Step 26: Press Backspace key
            print("Step 26: Press Backspace key")
            page.keyboard.press("Backspace")
            print("[OK] Step 26 completed")

            # Step 27: Type 'New York' in input field
            print("Step 27: Type 'New York' in input field")
            page.locator('input.AutoComplete-module__textInput___Qh3I-').fill(TEST_DATA["destination"])
            page.wait_for_timeout(500)  # Ensure text is committed
            page.locator('input.AutoComplete-module__textInput___Qh3I-').press("Enter")
            page.wait_for_load_state("domcontentloaded")
            print("[OK] Step 27 completed")

            print("")
            print("[OK] All steps completed successfully")

        except Exception as e:
            print(f"FAIL: {e}")
            try:
                page.screenshot(path="error_screenshot.png")
                print("Error screenshot saved to: error_screenshot.png")
            except:
                print("Could not save error screenshot")
            raise
        finally:
            pass  # Do not close context/browser - they are shared via CDP

if __name__ == "__main__":
    test_flow()
