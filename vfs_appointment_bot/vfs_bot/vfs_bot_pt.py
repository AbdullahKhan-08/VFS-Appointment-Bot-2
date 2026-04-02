import argparse
import logging
from typing import Dict, List

from playwright.sync_api import Page

from vfs_appointment_bot.vfs_bot.vfs_bot import VfsBot


class VfsBotPt(VfsBot):
    """
    VFS Bot implementation for Portugal appointments from Angola
    """

    def __init__(self, source_country_code: str):
        super().__init__()
        self.source_country_code = source_country_code
        self.destination_country_code = "PT"
        self.appointment_param_keys = [
            "visa_center",
            "visa_category",
            "visa_sub_category",
            "applicant_count",
        ]

    def login(self, page: Page, email_id: str, password: str) -> None:
        """
        Performs login steps specific to Portugal VFS appointments
        """
        try:
            logging.info("Starting Portugal VFS login process")

            # VFS uses Angola's 3-letter ISO code 'ago', NOT the 2-letter 'ao'
            # Config already has the correct URL — read it directly
            from vfs_appointment_bot.utils.config_reader import get_config_value
            login_url = get_config_value("vfs-url", "ao-pt", "https://visa.vfsglobal.com/ago/en/prt/login")
            home_url  = login_url.replace("/login", "/")

            current_url = page.url.lower()
            current_title = page.title().lower()
            
            # If we're not on the right domain, OR we're on a challenge page, OR the login form is missing
            # we may need to navigate (but we'll be very careful not to refresh if on a challenge)
            is_on_vfs = "vfsglobal.com" in current_url
            is_on_challenge = "just a moment" in current_title or "attention required" in current_title
            has_login_form = page.query_selector("input[type='email'], .login-form") is not None

            if not is_on_vfs:
                logging.info(f"Warming up session by visiting home page: {home_url}")
                page.goto(home_url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(3000)
                
                # Check for Cloudflare challenge on home page
                if not self.wait_for_cloudflare(page, 20000):
                    logging.info("Cloudflare challenge on home page taking longer than expected. Continuing...")

                logging.info(f"Navigating to login page: {login_url}")
                page.goto(login_url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(5000)
            elif not has_login_form and not is_on_challenge:
                logging.info(f"Login form not found. Navigating to login page: {login_url}")
                page.goto(login_url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(5000)

            # Specifically handle Cloudflare before checking for selectors
            if "just a moment" in page.title().lower() or "attention required" in page.title().lower() or "security verification" in page.title().lower() or "please wait" in page.title().lower():
                logging.info("Cloudflare challenge detected. Waiting for it to resolve...")
                if not self.wait_for_cloudflare(page, 120000): # Wait up to 2 minutes
                    logging.warning("Still stuck on challenge. The bot will pause. Please solve it manually in the browser window.")
                    page.wait_for_timeout(30000)

            # Accept cookies/consent if present
            for selector in [
                "button#onetrust-accept-btn-handler",
                "button:has-text('Accept')",
                "button:has-text('I agree')",
                "button:has-text('Accept all')",
                "[id*='cookie'] button",
            ]:
                try:
                    btn = page.query_selector(selector)
                    if btn and btn.is_visible():
                        btn.click()
                        page.wait_for_timeout(2000)
                        break
                except Exception:
                    pass

            # ── ROBUST EMAIL FILL ───────────────────────────────────────────
            email_locators_to_try = [
                page.get_by_placeholder("jane.doe@email.com"),
                page.locator("input[formcontrolname='username']"),
                page.get_by_label("Email id", exact=False),
                page.get_by_label("Email", exact=False)
            ]
            
            email_filled = False
            for loc in email_locators_to_try:
                try:
                    locator_first = loc.first
                    locator_first.wait_for(state="visible", timeout=15000)
                    locator_first.focus()
                    page.wait_for_timeout(500)
                    locator_first.fill(email_id) # Using fill is safe if element is correct
                    page.wait_for_timeout(500)
                    locator_first.press("Tab") # Trigger blur for Angular validation
                    email_filled = True
                    logging.info(f"Filled email using locator: {loc}")
                    break
                except Exception:
                    continue
            
            if not email_filled:
                logging.warning("Could not find a valid email input field.")

            # ── ROBUST PASSWORD FILL ────────────────────────────────────────
            password_locators_to_try = [
                page.get_by_placeholder("**********"),
                page.locator("input[formcontrolname='password']"),
                page.get_by_label("Password", exact=False)
            ]
            
            password_filled = False
            for loc in password_locators_to_try:
                try:
                    locator_first = loc.first
                    locator_first.wait_for(state="visible", timeout=10000)
                    locator_first.focus()
                    page.wait_for_timeout(500)
                    locator_first.fill(password)
                    page.wait_for_timeout(500)
                    locator_first.press("Tab")
                    password_filled = True
                    logging.info(f"Filled password using locator: {loc}")
                    break
                except Exception:
                    continue
            
            if not password_filled:
                logging.warning("Could not find a valid password input field.")

            # Click the login/sign-in button
            page.wait_for_timeout(2000)
            for btn_sel in [
                "button.btn-login",
                "button[type='submit']",
                "button:has-text('Sign In')",
                "button:has-text('Login')",
                "button:has-text('Log in')",
            ]:
                try:
                    btn = page.query_selector(btn_sel)
                    if btn and btn.is_visible():
                        btn.click()
                        break
                except Exception:
                    pass

            # Explicitly wait for the Angular app to load the dashboard component
            # Polling instead of wait_for_url handles SPAs much faster
            dashboard_reached = False
            for _ in range(180):
                if "dashboard" in page.url.lower():
                    dashboard_reached = True
                    break
                page.wait_for_timeout(1000)
                
            if dashboard_reached:
                logging.info("Successfully reached VFS dashboard!")
            else:
                logging.warning("Did not strictly hit dashboard URL within timeout, but checking if session is valid anyway.")

            page.wait_for_timeout(3000)
            logging.info("Portugal VFS login submitted")

        except Exception as e:
            logging.error(f"Portugal VFS login failed: {str(e)}")
            raise Exception(f"Portugal VFS login failed: {str(e)}")


    def check_for_appontment(self, page: Page, appointment_params: Dict[str, str]) -> List[str]:
        """
        Checks for available appointments in Portugal
        """
        try:
            logging.info("Checking Portugal appointment availability")

            # Natively trigger the correct Angular navigation by clicking the Booking button
            booking_clicked = False
            for btn_sel in [
                "text='Start New Booking'",
                "text='Book an appointment'",
                "text='Book now'",
                "text='Schedule Appointment'",
                "text='Schedule appointment'",
                "text='Apply for visa'",
                "button:has-text('Start New Booking')"
            ]:
                try:
                    btn = page.locator(btn_sel).first
                    btn.wait_for(state="visible", timeout=15000)
                    btn.click()
                    booking_clicked = True
                    logging.info(f"Navigated to booking page via UI button: {btn_sel}")
                    break
                except Exception:
                    continue
                    
            if not booking_clicked:
                logging.warning("Could not find native UI booking button. Falling back to hard URL redirect.")
                # Modern VFS typically routes to /schedule-appointment
                base_url = page.url
                if "dashboard" in base_url.lower():
                    booking_url = base_url.lower().replace("dashboard", "schedule-appointment")
                else:
                    from vfs_appointment_bot.utils.config_reader import get_config_value
                    base = get_config_value("vfs-url", "ao-pt", "https://visa.vfsglobal.com/ago/en/prt/login")
                    booking_url = base.replace("/login", "/schedule-appointment")
                page.goto(booking_url, wait_until="domcontentloaded", timeout=60000)
                
            # Wait strongly for the booking form to appear before attempting to fill details
            page.wait_for_selector("select[name='visaCategory'], mat-select, .booking-container", timeout=45000)
            
            # Select visa category and other parameters
            if appointment_params:
                self._fill_appointment_details(page, appointment_params)
            
            # Check for available slots
            available_slots = self._detect_available_slots(page)
            
            if available_slots:
                logging.info(f"Found {len(available_slots)} available slots in Portugal")
                return [slot['date'] for slot in available_slots]
            else:
                logging.info("No available slots found in Portugal")
                return []
                
        except Exception as e:
            logging.error(f"Portugal appointment check failed: {str(e)}")
            return []

    def _fill_appointment_details(self, page: Page, params: Dict[str, str]):
        """Fill appointment details from parameters"""
        control_names = {
            "visa_center": ["centerCode", "missionCode", "visaCenter"],
            "visa_category": ["visaCategoryCode", "visaCategory"],
            "visa_sub_category": ["visaSubCategoryCode", "visaSubCategory", "subCategory"]
        }
        
        for key, value in params.items():
            try:
                filled = False
                
                # 1. Try standard select first
                try:
                    for name in [key, key.replace("_", "")] + control_names.get(key, []):
                        selector = f"select[name='{name}'], select[formcontrolname='{name}']"
                        select_element = page.locator(selector).first
                        if select_element.is_visible(timeout=1000):
                            select_element.select_option(label=value)
                            filled = True
                            logging.info(f"Filled standard select for {key}")
                            break
                except Exception:
                    pass
                
                if filled:
                    continue

                # 2. Try Angular mat-select
                try:
                    for name in control_names.get(key, []) + [key, key.replace("_", "")]:
                        mat_selector = f"mat-select[formcontrolname='{name}']"
                        mat_element = page.locator(mat_selector).first
                        if mat_element.is_visible(timeout=2000):
                            mat_element.click()
                            page.wait_for_timeout(1000)
                            # Click the option with text matching 'value'
                            option = page.locator(f"mat-option:has-text('{value}')").first
                            if option.is_visible():
                                option.click()
                                filled = True
                                logging.info(f"Filled mat-select for {key}")
                                page.wait_for_timeout(1000)
                                break
                            else:
                                # Close the dropdown if option not found
                                page.keyboard.press("Escape")
                except Exception:
                    pass

                if not filled:
                    logging.warning(f"Could not find selector to fill {key} with {value}")

            except Exception as e:
                logging.warning(f"Error filling {key}: {str(e)}")

    def _detect_available_slots(self, page: Page) -> List[Dict]:
        """Detect available appointment slots"""
        slots = []
        try:
            # Wait for calendar or slot display
            page.wait_for_selector(".calendar-container, .slot-container", timeout=5000)
            
            # Look for available dates
            available_dates = page.query_selector_all(".available-date, .slot-available")
            
            for date_element in available_dates:
                date_text = date_element.text_content()
                if date_text:
                    slots.append({
                        "date": date_text.strip(),
                        "center": "Portugal VFS Center",
                        "available": True
                    })
                    
        except Exception as e:
            logging.warning(f"Slot detection error: {str(e)}")
            
        return slots

    def book_appointment(self, page: Page, slot_info: Dict) -> bool:
        """
        Books an appointment slot
        """
        try:
            logging.info(f"Booking appointment for {slot_info['date']}")
            
            # Click on the available date
            page.click(f"text='{slot_info['date']}'")
            
            # Select time slot if available
            page.wait_for_timeout(1000)
            time_slots = page.query_selector_all(".time-slot.available")
            if time_slots:
                time_slots[0].click()
            
            # Proceed to confirmation
            page.click("button:has-text('Continue')")
            page.wait_for_load_state("networkidle")
            
            # Fill applicant details (will be enhanced with profile management)
            profile_data = slot_info.get("profile")
            self._fill_applicant_details(page, profile_data)
            
            # Submit booking
            page.click("button:has-text('Confirm')")
            page.wait_for_load_state("networkidle")
            
            logging.info("Appointment booking submitted successfully")
            return True
            
        except Exception as e:
            logging.error(f"Appointment booking failed: {str(e)}")
            return False

    def pre_login_steps(self, page: Page) -> None:
        """Perform any pre-login steps required"""
        # Accept cookies if present
        try:
            cookie_button = page.query_selector("button:has-text('Accept'), button:has-text('I agree')")
            if cookie_button:
                cookie_button.click()
                page.wait_for_timeout(1000)
        except Exception:
            pass

        # Short fixed wait instead of networkidle (VFS SPA never triggers networkidle)
        page.wait_for_timeout(2000)


    def _fill_applicant_details(self, page: Page, profile=None):
        """Fill applicant details dynamically via Playwright and Profile object"""
        logging.info("Filling applicant details")
        if not profile:
            logging.warning("No profile object provided. Skipping applicant details.")
            return

        try:
            # Name processing
            names = profile.full_name.strip().split(' ', 1)
            first_name = names[0]
            last_name = names[1] if len(names) > 1 else first_name
            
            # Safe fill helper function
            def safe_fill(selectors, value):
                for sel in selectors:
                    try:
                        element = page.locator(sel).first
                        if element.is_visible(timeout=3000):
                            element.fill(value)
                            page.wait_for_timeout(300)
                            return True
                    except Exception:
                        continue
                return False

            safe_fill(["input[formcontrolname='firstName']", "input[formcontrolname='name']"], first_name)
            safe_fill(["input[formcontrolname='lastName']", "input[formcontrolname='surname']"], last_name)
            safe_fill(["input[formcontrolname='passportNumber']"], profile.passport_number)
            safe_fill(["input[formcontrolname='emailAddress']", "input[formcontrolname='email']"], profile.email)
            safe_fill(["input[formcontrolname='contactNumber']", "input[formcontrolname='phoneNumber']", "input[formcontrolname='mobile']"], profile.phone)

            # Date formatting to standard VFS typical DD/MM/YYYY
            def format_date(d_str):
                if d_str and '-' in d_str:
                    parts = d_str.split('-')
                    if len(parts) == 3 and len(parts[0]) == 4: # YYYY-MM-DD
                        return f"{parts[2]}/{parts[1]}/{parts[0]}"
                return d_str
                
            safe_fill(["input[formcontrolname='dateOfBirth']", "input[formcontrolname='dob']"], format_date(profile.date_of_birth))
            safe_fill(["input[formcontrolname='passportExpiryDate']", "input[formcontrolname='expiryDate']"], format_date(profile.passport_expiry))
            
            # Nationality mat-select
            try:
                nat_sel = page.locator("mat-select[formcontrolname='nationality'], mat-select[formcontrolname='countryOfBirth']").first
                if nat_sel.is_visible(timeout=2000):
                    nat_sel.click()
                    page.wait_for_timeout(500)
                    page.locator(f"mat-option:has-text('{profile.nationality}')").first.click()
            except Exception as e:
                logging.warning(f"Failed to set nationality natively: {str(e)}")

        except Exception as e:
            logging.error(f"Error filling applicant details: {str(e)}")