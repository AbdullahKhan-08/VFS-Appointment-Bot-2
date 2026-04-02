"""
chrome_launcher.py
==================
Launches the REAL Google Chrome with remote debugging enabled, then connects
to it via Playwright CDP.  This makes the browser 100% indistinguishable from
a human-operated session — Cloudflare fingerprinting passes because the
binary, its TLS fingerprint, the V8 version and all heap flags are exactly
those of the genuine Chrome release.

Usage (internal):
    from vfs_appointment_bot.utils.chrome_launcher import RealChromeLauncher
    launcher = RealChromeLauncher(user_data_dir="browser_profile")
    page    = launcher.start()          # opens Chrome, returns a Playwright Page
    ...
    launcher.stop()                     # closes Chrome process
"""

import logging
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# ── Locate real Chrome ────────────────────────────────────────────────────────
_CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
    # Edge as a reliable fallback (same Blink engine, passes CF just as well)
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

CDP_PORT = 9222


def find_chrome() -> Optional[str]:
    """Return the path to the first found real Chrome / Edge executable."""
    for p in _CHROME_CANDIDATES:
        if os.path.isfile(p):
            logger.info(f"Found real browser at: {p}")
            return p
    # Try PATH
    for name in ("chrome", "google-chrome", "chromium-browser", "msedge"):
        try:
            result = subprocess.run(
                ["where", name], capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                path = result.stdout.strip().splitlines()[0]
                if path:
                    logger.info(f"Found browser in PATH: {path}")
                    return path
        except Exception:
            pass
    return None


class RealChromeLauncher:
    """
    Manages a real Chrome process and a Playwright CDP connection to it.

    All cookies, sessions, and data are persisted in `user_data_dir` just like
    a normal Chrome profile — including Google sign-in, VFS sessions, history.
    """

    def __init__(
        self,
        user_data_dir: str = "browser_profile",
        cdp_port: int = CDP_PORT,
        headless: bool = False,
        start_url: str = "about:blank",
    ):
        self.chrome_path = find_chrome()
        self.user_data_dir = os.path.abspath(user_data_dir)
        self.cdp_port = cdp_port
        self.headless = headless
        self.start_url = start_url
        self._proc: Optional[subprocess.Popen] = None
        self._playwright = None
        self._browser = None
        self._context = None
        self._page = None

        os.makedirs(self.user_data_dir, exist_ok=True)

        if not self.chrome_path:
            raise RuntimeError(
                "Could not find real Chrome or Edge on this system.\n"
                "Please install Google Chrome: https://www.google.com/chrome/"
            )

    # ─────────────────────────────────────────────────────────────────────────
    def _build_chrome_args(self) -> list:
        args = [
            self.chrome_path,
            f"--remote-debugging-port={self.cdp_port}",
            f"--user-data-dir={self.user_data_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-default-apps",
            "--disable-popup-blocking",
            "--disable-translate",
            "--disable-sync",                     # avoid Google sync dialogs
            "--disable-background-networking",
            "--safebrowsing-disable-auto-update",
            "--password-store=basic",
            "--use-mock-keychain",
            "--disable-features=IsolateOrigins",
        ]
        if self.headless:
            args += ["--headless=new", "--disable-gpu"]
        else:
            args += ["--start-maximized"]
        args.append(self.start_url)
        return args

    def _wait_for_cdp(self, timeout: int = 30) -> bool:
        """Poll until Chrome's CDP endpoint is ready."""
        import urllib.request, urllib.error
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                urllib.request.urlopen(
                    f"http://127.0.0.1:{self.cdp_port}/json/version", timeout=2
                )
                return True
            except Exception:
                time.sleep(0.5)
        return False

    # ─────────────────────────────────────────────────────────────────────────
    def start(self):
        """
        Launch Chrome and connect Playwright via CDP.
        Returns a playwright `Page` object ready for automation.
        """
        from playwright.sync_api import sync_playwright

        logger.info(f"Launching real Chrome: {self.chrome_path}")
        logger.info(f"Profile directory   : {self.user_data_dir}")
        logger.info(f"CDP port            : {self.cdp_port}")

        self._proc = subprocess.Popen(
            self._build_chrome_args(),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        logger.info("Waiting for Chrome CDP endpoint …")
        if not self._wait_for_cdp(timeout=30):
            self._proc.terminate()
            raise RuntimeError(
                f"Chrome did not open CDP endpoint on port {self.cdp_port} within 30 s."
            )
        logger.info("CDP endpoint ready.")

        # Connect Playwright as a pure CDP client (no driver injection)
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.connect_over_cdp(
            f"http://127.0.0.1:{self.cdp_port}"
        )

        # Reuse existing context / tab if Chrome already has one open
        if self._browser.contexts:
            self._context = self._browser.contexts[0]
        else:
            self._context = self._browser.new_context()

        if self._context.pages:
            self._page = self._context.pages[0]
        else:
            self._page = self._context.new_page()

        # Minimal stealth: remove webdriver flag (CDP connect doesn't inject it
        # but be safe)
        self._page.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"
        )

        logger.info("Playwright connected to real Chrome via CDP ✓")
        return self._page

    # ─────────────────────────────────────────────────────────────────────────
    def stop(self):
        """Disconnect Playwright and terminate Chrome."""
        try:
            if self._browser:
                self._browser.close()
        except Exception:
            pass
        try:
            if self._playwright:
                self._playwright.stop()
        except Exception:
            pass
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5)
            except Exception:
                self._proc.kill()
        self._proc = None
        self._browser = None
        self._playwright = None
        logger.info("Chrome process stopped.")

    # ─────────────────────────────────────────────────────────────────────────
    def __enter__(self):
        return self.start()

    def __exit__(self, *_):
        self.stop()
