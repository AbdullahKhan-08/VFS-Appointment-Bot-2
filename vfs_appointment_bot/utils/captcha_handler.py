import logging
import time
from abc import ABC, abstractmethod
from typing import Dict, Optional
from playwright.sync_api import Page


class CaptchaHandler(ABC):
    """Abstract base class for captcha handling strategies"""
    
    @abstractmethod
    def detect_captcha(self, page: Page) -> bool:
        """Detect if captcha is present on the page"""
        pass
    
    @abstractmethod
    def solve_captcha(self, page: Page) -> bool:
        """Attempt to solve the captcha"""
        pass
    
    @abstractmethod
    def get_captcha_type(self, page: Page) -> str:
        """Identify the type of captcha"""
        pass


class ManualCaptchaHandler(CaptchaHandler):
    """Manual captcha solving with user input"""
    
    def detect_captcha(self, page: Page) -> bool:
        """Detect various types of captchas"""
        captcha_selectors = [
            "iframe[src*='recaptcha']",
            ".g-recaptcha",
            "#captcha",
            ".captcha-image",
            "img[src*='captcha']",
            "[data-captcha]",
            ".security-challenge"
        ]
        
        for selector in captcha_selectors:
            try:
                element = page.query_selector(selector)
                if element and element.is_visible():
                    logging.info(f"Captcha detected with selector: {selector}")
                    return True
            except Exception as e:
                logging.debug(f"Error checking captcha selector {selector}: {str(e)}")
        
        return False
    
    def solve_captcha(self, page: Page) -> bool:
        """Open popup for manual captcha solving"""
        try:
            logging.info("Manual captcha solving initiated")
            
            # Take screenshot for user reference
            screenshot_path = f"captcha_screenshot_{int(time.time())}.png"
            page.screenshot(path=screenshot_path)
            logging.info(f"Captcha screenshot saved: {screenshot_path}")
            
            # Wait for user to solve captcha
            logging.info("Please solve the captcha manually and press Enter to continue...")
            input("Press Enter after solving captcha...")
            
            # Verify captcha is solved
            if not self.detect_captcha(page):
                logging.info("Captcha appears to be solved")
                return True
            else:
                logging.warning("Captcha still detected after manual input")
                return False
                
        except Exception as e:
            logging.error(f"Manual captcha solving failed: {str(e)}")
            return False
    
    def get_captcha_type(self, page: Page) -> str:
        """Identify captcha type"""
        if page.query_selector("iframe[src*='recaptcha']") or page.query_selector(".g-recaptcha"):
            return "recaptcha"
        elif page.query_selector(".captcha-image") or page.query_selector("img[src*='captcha']"):
            return "image_captcha"
        elif page.query_selector("[data-captcha]"):
            return "custom_captcha"
        else:
            return "unknown"


class CaptchaServiceHandler(CaptchaHandler):
    """Captcha solving using external services"""
    
    def __init__(self, api_key: str, service: str = "2captcha"):
        self.api_key = api_key
        self.service = service
        self.base_url = self._get_service_url(service)
    
    def _get_service_url(self, service: str) -> str:
        """Get API URL for captcha service"""
        services = {
            "2captcha": "http://2captcha.com",
            "anticaptcha": "https://api.anti-captcha.com",
            "deathbycaptcha": "http://api.deathbycaptcha.com",
            "capsolver": "https://api.capsolver.com"
        }
        return services.get(service, "http://2captcha.com")
    
    def detect_captcha(self, page: Page) -> bool:
        """Same detection logic as manual handler"""
        manual_handler = ManualCaptchaHandler()
        return manual_handler.detect_captcha(page)
    
    def solve_captcha(self, page: Page) -> bool:
        """Solve captcha using external service"""
        try:
            captcha_type = self.get_captcha_type(page)
            logging.info(f"Attempting to solve {captcha_type} captcha via {self.service}")
            
            if captcha_type == "recaptcha":
                return self._solve_recaptcha(page)
            elif captcha_type == "image_captcha":
                return self._solve_image_captcha(page)
            else:
                logging.warning(f"Captcha type {captcha_type} not supported by service")
                return False
                
        except Exception as e:
            logging.error(f"Captcha service solving failed: {str(e)}")
            return False
    
    def _solve_recaptcha(self, page: Page) -> bool:
        """Solve reCAPTCHA using service"""
        try:
            # Get site key from page
            site_key_element = page.query_selector("[data-sitekey]")
            if not site_key_element:
                logging.error("Could not find site key for reCAPTCHA")
                return False
            
            site_key = site_key_element.get_attribute("data-sitekey")
            page_url = page.url
            
            # Here you would implement the actual API call to the captcha service
            # This is a placeholder implementation
            logging.info(f"Submitting reCAPTCHA to {self.service} - Site Key: {site_key}")
            
            # Simulate API call (replace with actual implementation)
            # response = self._submit_captcha_task(site_key, page_url)
            # solution = self._poll_for_solution(response['taskId'])
            
            # For now, fallback to manual
            logging.warning("Captcha service integration pending - falling back to manual")
            manual_handler = ManualCaptchaHandler()
            return manual_handler.solve_captcha(page)
            
        except Exception as e:
            logging.error(f"reCAPTCHA solving failed: {str(e)}")
            return False
    
    def _solve_image_captcha(self, page: Page) -> bool:
        """Solve image captcha using service"""
        try:
            # Take screenshot of captcha
            captcha_element = page.query_selector(".captcha-image, img[src*='captcha']")
            if not captcha_element:
                logging.error("Could not find image captcha element")
                return False
            
            # Save captcha image
            captcha_image = f"captcha_image_{int(time.time())}.png"
            captcha_element.screenshot(path=captcha_image)
            
            logging.info(f"Submitting image captcha to {self.service}")
            
            # Here you would implement the actual API call
            # This is a placeholder - replace with actual service integration
            logging.warning("Image captcha service integration pending")
            return False
            
        except Exception as e:
            logging.error(f"Image captcha solving failed: {str(e)}")
            return False
    
    def get_captcha_type(self, page: Page) -> str:
        """Same as manual handler"""
        manual_handler = ManualCaptchaHandler()
        return manual_handler.get_captcha_type(page)


class CaptchaManager:
    """Manages captcha detection and solving strategies"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.strategy = config.get("captcha_strategy", "manual")
        self.max_retries = config.get("captcha_max_retries", 3)
        self.handler = self._create_handler()
    
    def _create_handler(self) -> CaptchaHandler:
        """Create appropriate captcha handler based on configuration"""
        if self.strategy == "manual":
            return ManualCaptchaHandler()
        elif self.strategy == "service":
            api_key = self.config.get("captcha_api_key", "")
            service = self.config.get("captcha_service", "2captcha")
            if not api_key:
                logging.warning("Captcha API key not configured, falling back to manual")
                return ManualCaptchaHandler()
            return CaptchaServiceHandler(api_key, service)
        else:
            logging.warning(f"Unknown captcha strategy: {self.strategy}, using manual")
            return ManualCaptchaHandler()
    
    def handle_captcha(self, page: Page) -> bool:
        """Handle captcha if present"""
        try:
            if not self.handler.detect_captcha(page):
                return True  # No captcha to solve
            
            logging.info("Captcha detected, attempting to solve")
            captcha_type = self.handler.get_captcha_type(page)
            logging.info(f"Detected captcha type: {captcha_type}")
            
            for attempt in range(self.max_retries):
                logging.info(f"Captcha solving attempt {attempt + 1}/{self.max_retries}")
                
                if self.handler.solve_captcha(page):
                    logging.info("Captcha solved successfully")
                    return True
                
                if attempt < self.max_retries - 1:
                    logging.warning(f"Captcha solving failed, retrying in 5 seconds...")
                    time.sleep(5)
            
            logging.error("Failed to solve captcha after all retries")
            return False
            
        except Exception as e:
            logging.error(f"Captcha handling failed: {str(e)}")
            return False