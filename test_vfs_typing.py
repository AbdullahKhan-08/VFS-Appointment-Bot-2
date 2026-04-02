import time
import os
import sys

from vfs_appointment_bot.utils.config_reader import initialize_config, get_config_value
initialize_config()
from vfs_appointment_bot.utils.chrome_launcher import RealChromeLauncher

profile_dir = os.path.abspath("browser_profile")
url = "https://visa.vfsglobal.com/ago/en/prt/login"
email_id = get_config_value("vfs-credential", "email", "")
password = get_config_value("vfs-credential", "password", "")

launcher = RealChromeLauncher(user_data_dir=profile_dir, headless=True, start_url=url)
try:
    page = launcher.start()
    page.wait_for_timeout(5000)
    print("Wait for cloudflare...")
    for _ in range(15):
        t = page.title().lower()
        if "just a moment" in t or "attention required" in t or "verifying" in t:
            time.sleep(2)
        else:
            break
            
    print("Title:", page.title())
    time.sleep(5)
    
    # Accept cookies
    try:
        page.click("button#onetrust-accept-btn-handler", timeout=2000)
    except:
        pass
        
    print(f"Trying to enter email: {email_id} and password")
    
    # Let's find inputs
    inputs = page.locator("input").element_handles()
    print(f"Found {len(inputs)} inputs on page")
    for i, inp in enumerate(inputs):
        try:
            print(f"[{i}] type={inp.get_attribute('type')} id={inp.get_attribute('id')} name={inp.get_attribute('name')} formcontrolname={inp.get_attribute('formcontrolname')}")
        except:
            pass

    email_selector = "input[formcontrolname='username'], input[type='email'], input#mat-input-0, input[name='Email id']"
    email_locator = page.locator(email_selector).first
    email_locator.wait_for(state="visible", timeout=10000)
    
    print("Typing email...")
    email_locator.click()
    page.wait_for_timeout(500)
    email_locator.clear()
    email_locator.press_sequentially(email_id, delay=100)
    
    page.wait_for_timeout(1000)
    
    print("Typing password...")
    password_selector = "input[formcontrolname='password'], input[type='password'], input#mat-input-1"
    password_locator = page.locator(password_selector).first
    password_locator.wait_for(state="visible", timeout=10000)
    
    password_locator.click()
    page.wait_for_timeout(500)
    password_locator.clear()
    password_locator.press_sequentially(password, delay=100)
    
    page.wait_for_timeout(2000)
    page.screenshot(path="login_test.png", full_page=True)
    print("Saved screenshot to login_test.png")

except Exception as e:
    print("Error:", e)
finally:
    launcher.stop()
