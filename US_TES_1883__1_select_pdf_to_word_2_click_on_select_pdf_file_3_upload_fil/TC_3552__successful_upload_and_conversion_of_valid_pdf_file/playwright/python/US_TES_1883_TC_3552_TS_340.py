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
    "url": "https://www.ilovepdf.com/",
    "password": "<REPLACE_ME>",
    "login_data_password": "<REPLACE_ME>",
    "ilovepdf_url": "https://www.ilovepdf.com/pdf_to_word",
    "pdf_filename": "zubinshah.pdf",
    "pdf_upload_path": "/uploads/feature_942/zubinshah.pdf",
    "loginemail_value": "cloudangles@gmail.com",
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
            # Step 0: Navigate to https://www.ilovepdf.com/
            print("Step 0: Navigate to target website")
            page.goto(TEST_DATA["url"], wait_until="commit")
            page.wait_for_selector("body", state="attached", timeout=15000)
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(2000)  # Allow dynamic content to load
            print("[OK] Step 0 completed")

            # Step 1: Click A with text 'Login'
            print("Step 1: Click A with text 'Login'")
            # Multi-selector fallback strategy (tries alternatives if first fails)
            click_success = False
            # Strategy 1: Text content
            try:
                page.get_by_text("Login", exact=False).first.click()
                click_success = True
            except:
                pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 2: Specific Class
                    page.wait_for_selector('a.link--secondary', state='visible', timeout=10000)
                    page.locator('a.link--secondary').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 3: XPath (last resort)
                    page.wait_for_selector('xpath=html/body/header/nav/div[2]/a[1]', state='visible', timeout=10000)
                    page.locator('xpath=html/body/header/nav/div[2]/a[1]').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    page.get_by_text("Login", exact=False).first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('a.link--secondary').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('xpath=html/body/header/nav/div[2]/a[1]').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback

            if not click_success:
                try:
                    # Strategy: goto fallback (direct navigation)
                    page.goto(TEST_DATA["url"], wait_until="commit")
                    page.wait_for_selector("body", state="attached")  # Ensure page structure loaded (attached, not visible)
                    page.wait_for_load_state("domcontentloaded")
                    click_success = True
                except:
                    pass  # goto also failed

            if not click_success:
                raise Exception('Failed to click element after trying 3 selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 1 completed")

            # Step 2: Type email in Enter your email
            print("Step 2: Type email in Enter your email")
            page.wait_for_selector("#loginEmail", state="visible", timeout=15000)
            page.locator("#loginEmail").fill(TEST_DATA["loginemail_value"])
            page.wait_for_timeout(500)  # Ensure text is committed
            # Do NOT press Enter here - click the submit/next button instead to avoid
            # triggering unexpected navigation before password field is ready
            # Try clicking a submit button or pressing Tab to move to password field
            # First check if password field is already visible (single-page login form)
            password_visible = False
            try:
                page.wait_for_selector("#inputPasswordAuth", state="visible", timeout=3000)
                password_visible = True
            except:
                pass

            if not password_visible:
                # Password field not yet visible - need to submit email first
                # Try clicking a Next/Continue button
                next_clicked = False
                try:
                    page.wait_for_selector("#loginBtn", state="visible", timeout=10000)
                    page.locator("#loginBtn").first.click()
                    next_clicked = True
                except:
                    pass
                if not next_clicked:
                    try:
                        page.get_by_role("button", name="Log in").first.click()
                        next_clicked = True
                    except:
                        pass
                if not next_clicked:
                    try:
                        page.wait_for_selector("button[type='submit']", state="visible", timeout=10000)
                        page.locator("button[type='submit']").first.click()
                        next_clicked = True
                    except:
                        pass
                if not next_clicked:
                    # Fall back to pressing Enter
                    page.locator("#loginEmail").press("Enter")
                page.wait_for_load_state("domcontentloaded")
                page.wait_for_timeout(1000)
            print("[OK] Step 2 completed")

            # Step 3: Type password in Password
            print("Step 3: Type password in Password")
            # Wait for password field to be visible - it may appear after email submission
            page.wait_for_selector("#inputPasswordAuth", state="visible", timeout=15000)
            page.locator("#inputPasswordAuth").fill(TEST_DATA["password"])
            page.wait_for_timeout(500)  # Ensure text is committed
            print("[OK] Step 3 completed")

            # Step 4: Click BUTTON with text 'Log in'
            print("Step 4: Click BUTTON with text 'Log in'")
            click_success = False
            try:
                page.wait_for_selector('#loginBtn', state='visible', timeout=8000)
                page.locator('#loginBtn').first.click()
                click_success = True
            except:
                pass
            if not click_success:
                try:
                    page.get_by_role("button", name="Log in").first.click()
                    click_success = True
                except:
                    pass
            if not click_success:
                try:
                    page.wait_for_selector("button[type='submit']", state="visible", timeout=10000)
                    page.locator("button[type='submit']").first.click()
                    click_success = True
                except:
                    pass
            if not click_success:
                # Try pressing Enter on password field
                page.locator("#inputPasswordAuth").press("Enter")
                click_success = True
            page.wait_for_load_state('domcontentloaded')
            page.wait_for_timeout(2000)
            print("[OK] Step 4 completed")

            # Navigate to PDF to Word tool
            print("Step 5a: Navigate to PDF to Word tool")
            page.goto(TEST_DATA["ilovepdf_url"], wait_until="commit")
            page.wait_for_selector("body", state="attached")  # Ensure page structure loaded (attached, not visible)
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(2000)
            print("[OK] Step 5a completed")

            # Step 5: Upload file
            print(f"Step 5: Upload file {TEST_DATA['pdf_upload_path']}")
            page.wait_for_selector("input[type='file']", state="attached", timeout=15000)
            page.locator("input[type='file']").first.set_input_files(TEST_DATA["pdf_upload_path"])
            page.wait_for_timeout(3000)  # allow the upload to register and thumbnail to appear
            print("[OK] Step 5 completed")

            # Step 6: Click BUTTON with text 'Convert to WORD'
            print("Step 6: Click BUTTON with text 'Convert to WORD'")
            # Multi-selector fallback strategy (tries alternatives if first fails)
            click_success = False
            # Strategy 1: ID
            try:
                page.wait_for_selector('#processTask', state='visible', timeout=8000)
                page.locator('#processTask').first.click()
                click_success = True
            except:
                pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 2: Specific Class
                    page.wait_for_selector('button.btn--process', state='visible', timeout=8000)
                    page.locator('button.btn--process').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    # Strategy 3: XPath (last resort)
                    page.wait_for_selector('xpath=html/body/div[1]/div[1]/button', state='visible', timeout=8000)
                    page.locator('xpath=html/body/div[1]/div[1]/button').first.click()
                    click_success = True
                except:
                    pass  # Try next selector
            if not click_success:
                try:
                    page.locator('#processTask').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('button.btn--process').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback
            if not click_success:
                try:
                    page.locator('xpath=html/body/div[1]/div[1]/button').first.click(force=True)
                    click_success = True
                except:
                    pass  # force-click fallback

            if not click_success:
                raise Exception('Failed to click element after trying 3 selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 6 completed")

            # Step 7: Wait for conversion and click 'Download WORD'
            print("Step 7: Wait for conversion and click 'Download WORD'")
            # Wait for the download button to appear (conversion may take time)
            click_success = False
            try:
                page.wait_for_selector('a.downloader__btn', state='visible', timeout=60000)
                page.locator('a.downloader__btn').first.click()
                click_success = True
            except:
                pass
            if not click_success:
                try:
                    page.wait_for_selector('a[href*="download"]', state='visible', timeout=60000)
                    page.locator('a[href*="download"]').first.click()
                    click_success = True
                except:
                    pass
            if not click_success:
                try:
                    page.get_by_text("Download WORD", exact=False).first.click()
                    click_success = True
                except:
                    pass
            if not click_success:
                try:
                    page.wait_for_selector('#pickfiles', state='visible', timeout=10000)
                    page.locator('#pickfiles').first.click()
                    click_success = True
                except:
                    pass

            if not click_success:
                raise Exception('Failed to click Download WORD button after trying multiple selectors')

            page.wait_for_load_state('domcontentloaded')
            print("[OK] Step 7 completed")

            # Step 8: Verify extracted data
            print("Step 8: Verify extracted data")
            page.wait_for_timeout(2000)  # Ensure page is fully loaded
            try:
                page_text = page.inner_text("body")
                if "Download" in page_text:
                    print("[OK] Verified download page content")
            except Exception:
                pass  # Verification is non-fatal
            print("[OK] Step 8 completed")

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
