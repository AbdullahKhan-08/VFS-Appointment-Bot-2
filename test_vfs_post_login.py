import time
import os
import sys

from vfs_appointment_bot.utils.config_reader import initialize_config, get_config_value
from vfs_appointment_bot.utils.chrome_launcher import RealChromeLauncher

project_root = os.path.abspath(os.path.dirname(__file__))
initialize_config(config_dir=os.path.join(project_root, "config"))

profile_dir = os.path.abspath("browser_profile")
url = "https://visa.vfsglobal.com/ago/en/bra/login"
email_id = get_config_value("vfs-credential", "email", "")
password = get_config_value("vfs-credential", "password", "")

launcher = RealChromeLauncher(user_data_dir=profile_dir, headless=True, start_url=url)
try:
    page = launcher.start()
    page.wait_for_timeout(5000)
    for _ in range(15):
        t = page.title().lower()
        if "just a moment" in t or "attention required" in t or "verifying" in t:
            time.sleep(2)
        else:
            break
            
    print("Pre-Login Title:", page.title())
    time.sleep(3)
    
    # Try typing credentials robustly
    email_locators = [
        page.get_by_placeholder("jane.doe@email.com"),
        page.locator("input[formcontrolname='username']"),
        page.get_by_label("Email", exact=False)
    ]
    for loc in email_locators:
        try:
            loc.first.wait_for(state="visible", timeout=10000)
            loc.first.focus()
            page.wait_for_timeout(500)
            loc.first.fill(email_id)
            page.wait_for_timeout(500)
            loc.first.press("Tab")
            break
        except:
            pass

    password_locators = [
        page.get_by_placeholder("**********"),
        page.locator("input[formcontrolname='password']"),
        page.get_by_label("Password", exact=False)
    ]
    for loc in password_locators:
        try:
            loc.first.wait_for(state="visible", timeout=5000)
            loc.first.focus()
            page.wait_for_timeout(500)
            loc.first.fill(password)
            page.wait_for_timeout(500)
            loc.first.press("Tab")
            break
        except:
            pass
            
    print("Filled credentials. Clicking login.")
    
    for btn_sel in [
        "button.btn-login",
        "button[type='submit']",
        "button:has-text('Sign In')"
    ]:
        try:
            btn = page.query_selector(btn_sel)
            if btn and btn.is_visible():
                btn.click()
                break
        except:
            pass
            
    print("Clicked sign in. Waiting up to 15s for URL change...")
    
    # Wait to see where it goes
    for i in range(15):
        time.sleep(1)
        print(f"[{i}] URL:", page.url)
        content = page.content()
        if "dashboard" in page.url.lower():
            break
            
    page.screenshot(path="post_login.png", full_page=True)
    print("Done. Final URL:", page.url)

except Exception as e:
    print("Error:", e)
finally:
    launcher.stop()
