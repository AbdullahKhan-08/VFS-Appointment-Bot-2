import time
import os
import sys

from vfs_appointment_bot.utils.config_reader import initialize_config
initialize_config()
from vfs_appointment_bot.utils.chrome_launcher import RealChromeLauncher

profile_dir = os.path.abspath("browser_profile")
url = "https://visa.vfsglobal.com/ago/en/bra/login"

launcher = RealChromeLauncher(user_data_dir=profile_dir, headless=False, start_url=url)
try:
    page = launcher.start()
    page.wait_for_timeout(10000)
    print("Title 1:", page.title())

    # wait for cloudflare to pass if present
    for _ in range(15):
        if "just a moment" in page.title().lower() or "attention required" in page.title().lower() or "verifying" in page.title().lower() or "security" in page.title().lower():
            time.sleep(2)
        else:
            break
            
    print("Title 2:", page.title())
    
    # Try to accept cookies
    try:
        page.click("button#onetrust-accept-btn-handler", timeout=5000)
        print("Accepted cookies")
    except Exception:
        print("No cookie banner")

    try:
        page.wait_for_selector("input", timeout=45000)
    except Exception:
        print("Timeout waiting for input")
    
    html = page.evaluate("document.body.innerHTML")
    with open("page_dump.html", "w", encoding="utf-8") as f:
         f.write(html)
         
    print("Inputs:")
    for inp in page.locator("input").element_handles():
        print(inp.get_attribute("id"), inp.get_attribute("type"), inp.get_attribute("formcontrolname"))

except Exception as e:
    print("Error:", e)
finally:
    launcher.stop()
