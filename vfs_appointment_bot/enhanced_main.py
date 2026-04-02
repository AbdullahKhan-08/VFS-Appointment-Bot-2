import argparse
import logging
import os
import sys
import time
from datetime import datetime
from typing import Dict, List, Optional

from playwright.sync_api import Page

from vfs_appointment_bot.utils.config_reader import get_config_value, initialize_config
from vfs_appointment_bot.utils.timer import countdown
from vfs_appointment_bot.utils.profile_manager import ProfileManager, ApplicantProfile
from vfs_appointment_bot.utils.captcha_handler import CaptchaManager
from vfs_appointment_bot.utils.proxy_manager import ProxyManager, IPRotationManager, DEFAULT_PROXIES
from vfs_appointment_bot.utils.vfs_logger import VFSLogger, EventType, LogLevel
from vfs_appointment_bot.utils.chrome_launcher import RealChromeLauncher
from vfs_appointment_bot.vfs_bot.vfs_bot import LoginError
from vfs_appointment_bot.vfs_bot.vfs_bot_factory import (
    UnsupportedCountryError,
    get_vfs_bot,
)


class EnhancedVFSBot:
    """Enhanced VFS Bot with advanced features for Angola → Brazil/Portugal routes"""
    
    def __init__(self):
        self.config = {}
        self.profile_manager = None
        self.captcha_manager = None
        self.proxy_manager = None
        self.ip_rotation_manager = None
        self.logger = None
        self.session_stats = {
            "slots_detected": 0,
            "booking_attempts": 0,
            "booking_successes": 0,
            "captcha_encounters": 0,
            "proxy_rotations": 0,
            "start_time": time.time()
        }
    
    def initialize(self, args: argparse.Namespace):
        """Initialize all components"""
        try:
            # Initialize configuration with absolute path to project root config/
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(project_root, "config")
            initialize_config(config_dir=config_path)
            
            # Setup logging
            self.logger = VFSLogger()
            
            # Initialize profile manager
            profiles_file = get_config_value("default", "profiles_file", "profiles.json")
            self.profile_manager = ProfileManager(profiles_file)
            
            # Initialize captcha handling
            captcha_config = {
                "captcha_strategy": get_config_value("default", "captcha_handling", "manual"),
                "captcha_api_key": get_config_value("captcha", "api_key", ""),
                "captcha_service": get_config_value("captcha", "service", "2captcha"),
                "captcha_max_retries": int(get_config_value("default", "max_retries", "3"))
            }
            self.captcha_manager = CaptchaManager(captcha_config)
            
            # Initialize proxy management
            proxy_rotation_enabled = get_config_value("default", "proxy_rotation", "false").lower() == "true"
            proxy_section_enabled = get_config_value("proxy", "enabled", "false").lower() == "true"
            use_proxies_setting = get_config_value("proxy", "use_proxies", "false").lower() == "true"
            
            if proxy_rotation_enabled or proxy_section_enabled or use_proxies_setting:
                # Load proxy configurations
                proxy_configs = self._load_proxy_configs()
                self.proxy_manager = ProxyManager(proxy_configs)
                self.ip_rotation_manager = IPRotationManager(self.proxy_manager)
            else:
                self.proxy_manager = None
                self.ip_rotation_manager = None
            
            self.logger.log_event(
                EventType.SYSTEM_START,
                args.source_country_code,
                args.destination_country_code,
                "Enhanced VFS Bot initialized successfully",
                level=LogLevel.INFO
            )
            
            return True
            
        except Exception as e:
            logging.error(f"Failed to initialize Enhanced VFS Bot: {str(e)}")
            return False
    
    def _load_proxy_configs(self) -> List:
        """Load proxy configurations from config"""
        # For now, use default proxies
        # In production, load from configuration file or database
        return DEFAULT_PROXIES
    
    def run_appointment_monitoring(self, args: argparse.Namespace):
        """Run continuous appointment monitoring with enhanced features"""
        try:
            self.logger.log_event(
                EventType.SYSTEM_START,
                args.source_country_code,
                args.destination_country_code,
                "Starting appointment monitoring",
                level=LogLevel.INFO
            )
            
            # Get high priority profiles first
            high_priority_profiles = self.profile_manager.get_high_priority_profiles()
            if high_priority_profiles:
                self.logger.log_event(
                    EventType.SYSTEM_INFO,
                    args.source_country_code,
                    args.destination_country_code,
                    f"Found {len(high_priority_profiles)} high priority profiles",
                    level=LogLevel.INFO
                )
            
            # ── Use REAL Google Chrome via CDP ─────────────────────────────
            # Cloudflare fingerprinting is defeated because we connect to the
            # genuine Chrome binary.  Its TLS stack, JS heap layout, and all
            # HTTP/2 settings are identical to a human-controlled session.
            headless    = get_config_value("browser", "headless", "false").lower() == "true"
            user_data_dir = os.path.abspath(
                get_config_value("browser", "user_data_dir", "browser_profile")
            )

            launcher = RealChromeLauncher(
                user_data_dir=user_data_dir,
                headless=headless,
            )

            try:
                page = launcher.start()

                # Get appropriate VFS bot for destination country
                vfs_bot = get_vfs_bot(args.source_country_code, args.destination_country_code)

                # Main monitoring loop
                interval   = int(get_config_value("default", "interval", "5"))
                max_retries = int(get_config_value("default", "max_retries", "5"))

                while True:
                    try:
                        if self.ip_rotation_manager:
                            self.ip_rotation_manager.simulate_human_behavior(1, 3)

                        appointments_found = self._check_appointments_with_retry(
                            page, vfs_bot, args, max_retries
                        )

                        if appointments_found:
                            self._process_found_appointments(page, vfs_bot, args)

                        countdown(interval)

                    except KeyboardInterrupt:
                        self.logger.log_event(
                            EventType.SYSTEM_STOP,
                            args.source_country_code,
                            args.destination_country_code,
                            "Monitoring stopped by user",
                            level=LogLevel.INFO
                        )
                        break
                    except Exception as e:
                        self.logger.log_event(
                            EventType.SYSTEM_ERROR,
                            args.source_country_code,
                            args.destination_country_code,
                            f"Error during monitoring: {str(e)}",
                            level=LogLevel.ERROR
                        )
                        if "rate limit" in str(e).lower():
                            if self.ip_rotation_manager:
                                self.ip_rotation_manager.handle_rate_limit(60)
                        countdown(interval * 4)
            finally:
                launcher.stop()
                
        except UnsupportedCountryError as e:
            self.logger.log_event(
                EventType.SYSTEM_ERROR,
                args.source_country_code,
                args.destination_country_code,
                f"Unsupported country: {str(e)}",
                level=LogLevel.ERROR
            )
        except Exception as e:
            self.logger.log_event(
                EventType.SYSTEM_ERROR,
                args.source_country_code,
                args.destination_country_code,
                f"Fatal error: {str(e)}",
                level=LogLevel.CRITICAL
            )
    
    def _setup_browser_config(self) -> Dict:
        """[Legacy] Returns only valid launch kwargs."""
        return {
            "headless": get_config_value("browser", "headless", "false").lower() == "true",
            "slow_mo": 80,
        }

    # _navigate_to_vfs is defined before _check_appointments_with_retry below
    
    def _navigate_to_vfs(self, page: Page, source_country_code: str, destination_country_code: str):
        """Navigate to the VFS login URL with blank-page detection and reload fallback."""
        url_key = f"{source_country_code.lower()}-{destination_country_code.lower()}"
        vfs_url = get_config_value("vfs-url", url_key, None)
        if not vfs_url:
            # Construct URL from convention if not in config
            dest_map = {"BR": "bra", "PT": "prt", "DE": "deu", "IT": "ita"}
            dest_code = dest_map.get(destination_country_code.upper(), destination_country_code.lower())
            vfs_url = f"https://visa.vfsglobal.com/{source_country_code.lower()}/en/{dest_code}/login"

        # Only navigate if not already on the VFS login page or challenge page
        current_url = page.url.lower()
        current_title = page.title().lower()
        
        if vfs_url.lower() in current_url and "just a moment" not in current_title and "attention required" not in current_title:
            # Check if login form is already present
            if page.query_selector("input[type='email'], .login-form"):
                self.logger.log_event(
                    EventType.SYSTEM_INFO,
                    source_country_code,
                    destination_country_code,
                    "Already on VFS login page. Skipping navigation.",
                    level=LogLevel.INFO
                )
                return

        self.logger.log_event(
            EventType.SYSTEM_INFO,
            source_country_code,
            destination_country_code,
            f"Navigating to VFS: {vfs_url}",
            level=LogLevel.INFO
        )

        # Use domcontentloaded — VFS is an Angular SPA and never reaches networkidle
        try:
            page.goto(vfs_url, wait_until="domcontentloaded", timeout=60000)
        except Exception:
            # Timeout on navigation is recoverable — the page may still be usable
            pass

        # Extra buffer for SPA JS to bootstrap
        page.wait_for_timeout(3000)

        # ── Cloudflare / Turnstile handling ────────────────────────────────
        # With REAL Chrome the auto-solve usually completes in 2-5 seconds.
        # We poll every 2 s for up to 90 s.  We do NOT reload — reloading
        # resets the challenge and is the #1 cause of the infinite CF loop.
        CF_TITLES  = ("just a moment", "attention required",
                       "security verification", "please wait", "verifying")
        GOOD_SELS  = (
            "input[type='email']",
            "input[formcontrolname='username']",
            "button:has-text('Sign In')",
            ".navbar-brand",
            "button:has-text('Accept')",
        )

        def _on_challenge():
            t = page.title().lower()
            return any(k in t for k in CF_TITLES)

        def _login_form_ready():
            for sel in GOOD_SELS:
                try:
                    if page.query_selector(sel):
                        return True
                except Exception:
                    pass
            return False

        if _on_challenge():
            self.logger.log_event(
                EventType.SYSTEM_INFO,
                source_country_code,
                destination_country_code,
                "Cloudflare challenge detected — real Chrome will auto-solve it (waiting up to 90 s).",
                level=LogLevel.INFO,
            )
            for _elapsed in range(45):          # 45 × 2 s = 90 s max
                page.wait_for_timeout(2000)
                if not _on_challenge() and _login_form_ready():
                    self.logger.log_event(
                        EventType.SYSTEM_INFO,
                        source_country_code,
                        destination_country_code,
                        f"Cloudflare challenge passed after ~{(_elapsed+1)*2} s ✓",
                        level=LogLevel.INFO,
                    )
                    break
            else:
                self.logger.log_event(
                    EventType.SYSTEM_INFO,
                    source_country_code,
                    destination_country_code,
                    "Cloudflare still showing after 90 s. Continuing anyway — the page may still be usable.",
                    level=LogLevel.WARNING,
                )


    def _check_appointments_with_retry(self, page: Page, vfs_bot, args: argparse.Namespace, max_retries: int) -> bool:
        """Check appointments with retry logic and captcha handling"""
        # Load credentials from config
        email_id = get_config_value("vfs-credential", "email", "")
        password_val = get_config_value("vfs-credential", "password", "")

        for attempt in range(max_retries):
            try:
                self.logger.log_event(
                    EventType.BOOKING_ATTEMPT,
                    args.source_country_code,
                    args.destination_country_code,
                    f"Appointment check attempt {attempt + 1}/{max_retries}",
                    level=LogLevel.INFO
                )

                # ── Step 1: Navigate to VFS login page ──────────────────────────
                self._navigate_to_vfs(page, args.source_country_code, args.destination_country_code)

                # ── Step 2: Handle captcha if already visible ────────────────────
                if self.captcha_manager:
                    if not self.captcha_manager.handle_captcha(page):
                        self.logger.log_event(
                            EventType.CAPTCHA_DETECTED,
                            args.source_country_code,
                            args.destination_country_code,
                            "Captcha handling failed, retrying",
                            level=LogLevel.WARNING
                        )
                        continue

                # ── Step 3: Pre-login steps (cookie accept, language etc.) ────────
                try:
                    vfs_bot.pre_login_steps(page)
                except Exception:
                    pass

                # ── Step 4: Login ─────────────────────────────────────────────────
                # vfs_bot_br/pt login() does its own goto() internally as a fallback,
                # but navigation has already happened above so it will just refill.
                try:
                    vfs_bot.login(page, email_id, password_val)
                except Exception as login_err:
                    raise LoginError(str(login_err))

                self.logger.log_event(
                    EventType.LOGIN_SUCCESS,
                    args.source_country_code,
                    args.destination_country_code,
                    "Login successful",
                    level=LogLevel.INFO
                )

                # ── Step 5: Check for appointments ───────────────────────────────
                appointment_params = {}
                if hasattr(args, 'appointment_params') and args.appointment_params:
                    appointment_params = args.appointment_params

                dates = vfs_bot.check_for_appontment(page, appointment_params)

                if dates:
                    self.logger.log_event(
                        EventType.SLOT_DETECTED,
                        args.source_country_code,
                        args.destination_country_code,
                        f"Available appointments detected: {', '.join(dates)}",
                        level=LogLevel.INFO
                    )
                    return True

                return False

            except LoginError as e:
                self.logger.log_event(
                    EventType.LOGIN_FAILED,
                    args.source_country_code,
                    args.destination_country_code,
                    f"Login failed: {str(e)}",
                    level=LogLevel.ERROR
                )
                if attempt < max_retries - 1:
                    time.sleep(5)
                else:
                    raise

            except Exception as e:
                self.logger.log_event(
                    EventType.SYSTEM_ERROR,
                    args.source_country_code,
                    args.destination_country_code,
                    f"Check attempt failed: {str(e)}",
                    level=LogLevel.ERROR
                )
                if attempt < max_retries - 1:
                    time.sleep(5)
                else:
                    raise

        return False
    
    def _process_found_appointments(self, page: Page, vfs_bot, args: argparse.Namespace):
        """Process found appointments with profile management"""
        try:
            # Get profiles to use (high priority first)
            profiles_to_use = self.profile_manager.get_high_priority_profiles()
            if not profiles_to_use:
                profiles_to_use = self.profile_manager.get_all_profiles()[:1]  # Use first available
            
            for profile in profiles_to_use:
                self.logger.log_event(
                    EventType.BOOKING_ATTEMPT,
                    args.source_country_code,
                    args.destination_country_code,
                    f"Attempting booking for profile: {profile.profile_id}",
                    profile_id=profile.profile_id,
                    level=LogLevel.INFO
                )
                
                # Attempt booking with this profile
                success = vfs_bot.book_appointment(page, {"profile": profile})
                
                if success:
                    self.logger.log_event(
                        EventType.BOOKING_SUCCESS,
                        args.source_country_code,
                        args.destination_country_code,
                        f"Appointment booked successfully for profile: {profile.profile_id}",
                        profile_id=profile.profile_id,
                        level=LogLevel.INFO
                    )
                    
                    # Send notifications
                    self._send_booking_notifications(profile, args)
                    break
                else:
                    self.logger.log_event(
                        EventType.BOOKING_FAILED,
                        args.source_country_code,
                        args.destination_country_code,
                        f"Booking failed for profile: {profile.profile_id}",
                        profile_id=profile.profile_id,
                        level=LogLevel.WARNING
                    )
        
        except Exception as e:
            self.logger.log_event(
                EventType.BOOKING_FAILED,
                args.source_country_code,
                args.destination_country_code,
                f"Error processing appointments: {str(e)}",
                level=LogLevel.ERROR
            )
    
    def _send_booking_notifications(self, profile: ApplicantProfile, args: argparse.Namespace):
        """Send notifications when booking is successful"""
        try:
            # Get notification client
            from vfs_appointment_bot.notification.notification_client_factory import get_notification_client
            notification_client = get_notification_client()
            
            if notification_client:
                message = f"🎉 VISA APPOINTMENT BOOKED!\n" \
                         f"Profile: {profile.full_name}\n" \
                         f"From: {args.source_country_code} → {args.destination_country_code}\n" \
                         f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                
                notification_client.send(message)
                
                self.logger.log_event(
                    EventType.BOOKING_SUCCESS,
                    args.source_country_code,
                    args.destination_country_code,
                    "Booking notification sent successfully",
                    profile_id=profile.profile_id,
                    level=LogLevel.INFO
                )
        
        except Exception as e:
            self.logger.log_event(
                EventType.BOOKING_SUCCESS,
                args.source_country_code,
                args.destination_country_code,
                f"Failed to send booking notification: {str(e)}",
                profile_id=profile.profile_id,
                level=LogLevel.WARNING
            )
    
    def get_session_report(self) -> Dict:
        """Get comprehensive session report"""
        return self.logger.get_session_report()
    
    def export_logs(self, format: str = "csv") -> str:
        """Export logs in various formats"""
        return self.logger.export_logs(format)


def main():
    """Enhanced main function with comprehensive VFS appointment monitoring"""
    parser = argparse.ArgumentParser(description="Enhanced VFS Appointment Bot")
    parser.add_argument(
        "-sc", "--source-country-code",
        required=True,
        help="Source country code (e.g., AO for Angola)"
    )
    parser.add_argument(
        "-dc", "--destination-country-code",
        required=True,
        help="Destination country code (e.g., BR for Brazil, PT for Portugal)"
    )
    parser.add_argument(
        "-ap", "--appointment-params",
        help="Appointment parameters as comma-separated key=value pairs"
    )
    parser.add_argument(
        "--profile-id",
        help="Specific profile ID to use for booking"
    )
    parser.add_argument(
        "--continuous",
        action="store_true",
        help="Run in continuous monitoring mode"
    )
    
    args = parser.parse_args()
    
    # Parse appointment parameters
    if args.appointment_params:
        try:
            args.appointment_params = {
                key.strip(): value.strip()
                for key, value in (item.split("=") for item in args.appointment_params.split(","))
            }
        except ValueError:
            parser.error("Invalid appointment parameters format. Use key=value,key2=value2")
    
    # Initialize and run enhanced bot
    enhanced_bot = EnhancedVFSBot()
    
    if enhanced_bot.initialize(args):
        enhanced_bot.run_appointment_monitoring(args)
        
        # Print session report
        report = enhanced_bot.get_session_report()
        print("\n" + "="*50)
        print("SESSION REPORT")
        print("="*50)
        print(f"Duration: {report['duration_minutes']:.2f} minutes")
        print(f"Success Rate: {report['success_rate']:.1f}%")
        print(f"Slots Detected: {report['statistics']['slots_detected']}")
        print(f"Booking Attempts: {report['statistics']['booking_attempts']}")
        print(f"Booking Successes: {report['statistics']['booking_successes']}")
        print(f"Captcha Encounters: {report['statistics']['captcha_encounters']}")
        print("="*50)


if __name__ == "__main__":
    main()