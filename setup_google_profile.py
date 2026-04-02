"""
setup_google_profile.py
========================
Run this script ONCE to set up your browser profile.

It launches the REAL Google Chrome (not Playwright's Chromium) using your
local Chrome installation.  Log in to Google, then close the window.

Everything - cookies, Google session, history - is saved to browser_profile/
and the bot will reuse it on every subsequent run.

Usage:
    python setup_google_profile.py
"""

import logging
import os
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from vfs_appointment_bot.utils.chrome_launcher import RealChromeLauncher, find_chrome
except ImportError:
    logging.error("Cannot import chrome_launcher. Make sure you are in the project root.")
    sys.exit(1)


def main():
    profile_dir = os.path.abspath("browser_profile")
    os.makedirs(profile_dir, exist_ok=True)

    chrome = find_chrome()
    if not chrome:
        logging.error(
            "Google Chrome not found on this system.\n"
            "Please install it from: https://www.google.com/chrome/"
        )
        sys.exit(1)

    logging.info("=" * 65)
    logging.info("  VFS Bot — Browser Profile Setup (Real Chrome)")
    logging.info("=" * 65)
    logging.info(f"  Chrome path  : {chrome}")
    logging.info(f"  Profile dir  : {profile_dir}")
    logging.info("")
    logging.info("  Steps:")
    logging.info("    1. A real Chrome window will open.")
    logging.info("    2. Sign into Google with your account.")
    logging.info("    3. (Optional) Visit visa.vfsglobal.com and log in.")
    logging.info("    4. Close the Chrome window when done.")
    logging.info("    All sessions will be saved automatically.")
    logging.info("=" * 65)

    launcher = RealChromeLauncher(
        user_data_dir=profile_dir,
        headless=False,
        start_url="https://www.google.com",
    )

    try:
        page = launcher.start()
        logging.info("Chrome is open. Please log in to Google, then CLOSE the window.")

        # Wait for the Chrome process to die (user closed the window)
        launcher._proc.wait()
        logging.info("")
        logging.info("✅  Profile saved successfully!")
        logging.info(f"   Location: {profile_dir}")
        logging.info("   The bot will now use this profile on every run.")
    except Exception as e:
        logging.error(f"Error: {e}")
    finally:
        # Don't kill — user already closed it
        try:
            launcher._playwright.stop()
        except Exception:
            pass


if __name__ == "__main__":
    main()
