import time
import os
import sys

from vfs_appointment_bot.utils.config_reader import initialize_config, get_config_value
from vfs_appointment_bot.utils.chrome_launcher import RealChromeLauncher

project_root = os.path.abspath(os.path.dirname(__file__))
initialize_config(config_dir=os.path.join(project_root, "config"))

profile_dir = os.path.abspath("browser_profile")
url = "https://visa.vfsglobal.com/ago/en/bra/dashboard"

launcher = RealChromeLauncher(user_data_dir=profile_dir, headless=True, start_url=url)
try:
    page = launcher.start()
    page.wait_for_timeout(10000)
    print("Dashboard URL:", page.url)
    
    buttons = page.locator("button").all_inner_texts()
    links = page.locator("a").all_inner_texts()
    
    print("Buttons on page:", buttons)
    print("Links on page:", links)
    
    html = page.evaluate("document.body.innerHTML")
    with open("dashboard_dump.html", "w", encoding="utf-8") as f:
         f.write(html)
         
    page.screenshot(path="debug_dashboard.png", full_page=True)
except Exception as e:
    print("Error:", e)
finally:
    launcher.stop()
