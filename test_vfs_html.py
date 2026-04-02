import time
import os
import sys

from vfs_appointment_bot.utils.config_reader import initialize_config, get_config_value
from vfs_appointment_bot.utils.chrome_launcher import RealChromeLauncher
initialize_config()

profile_dir = os.path.abspath("browser_profile")
url = "https://visa.vfsglobal.com/ago/en/prt/login"

launcher = RealChromeLauncher(user_data_dir=profile_dir, headless=False, start_url=url)
try:
    page = launcher.start()
    page.wait_for_timeout(5000)
    for _ in range(15):
        t = page.title().lower()
        if "just a moment" in t or "attention required" in t or "verifying" in t:
            time.sleep(2)
        else:
            break
            
    print("Title:", page.title())
    time.sleep(10)
    
    # Dump HTML of everything
    html = page.evaluate("document.body.innerHTML")
    with open("full_page_debug.html", "w", encoding="utf-8") as f:
        f.write(html)
        
    print("Done dumping HTML.")

except Exception as e:
    print("Error:", e)
finally:
    launcher.stop()
