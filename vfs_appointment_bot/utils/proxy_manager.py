import logging
import random
import time
from typing import List, Dict, Optional
from dataclasses import dataclass
import requests


@dataclass
class ProxyConfig:
    """Configuration for proxy settings"""
    host: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None
    country: str = "US"
    type: str = "residential"  # residential, mobile, datacenter
    rotation_interval: int = 300  # seconds
    max_failures: int = 3


class ProxyManager:
    """Manages proxy rotation and IP management"""
    
    def __init__(self, proxies: List[ProxyConfig]):
        self.proxies = proxies
        self.current_proxy_index = 0
        self.proxy_failures = {}
        self.last_rotation = time.time()
        self.session_stats = {}
    
    def get_current_proxy(self) -> Optional[ProxyConfig]:
        """Get the current active proxy"""
        if not self.proxies:
            return None
        
        # Check if rotation is needed
        if time.time() - self.last_rotation > self.proxies[self.current_proxy_index].rotation_interval:
            self.rotate_proxy()
        
        return self.proxies[self.current_proxy_index]
    
    def rotate_proxy(self) -> bool:
        """Rotate to the next available proxy"""
        if not self.proxies:
            return False
        
        # Find next proxy that hasn't exceeded max failures
        for i in range(len(self.proxies)):
            self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxies)
            proxy = self.proxies[self.current_proxy_index]
            
            failures = self.proxy_failures.get(proxy.host, 0)
            if failures < proxy.max_failures:
                self.last_rotation = time.time()
                logging.info(f"Rotated to proxy: {proxy.host}:{proxy.port} ({proxy.country})")
                return True
        
        logging.warning("All proxies have exceeded max failures")
        return False
    
    def mark_proxy_failure(self, proxy: ProxyConfig):
        """Mark a proxy as failed"""
        self.proxy_failures[proxy.host] = self.proxy_failures.get(proxy.host, 0) + 1
        logging.warning(f"Proxy {proxy.host} marked as failed ({self.proxy_failures[proxy.host]} failures)")
        
        # Rotate to next proxy if current one fails
        if self.proxy_failures[proxy.host] >= proxy.max_failures:
            logging.error(f"Proxy {proxy.host} exceeded max failures, rotating")
            self.rotate_proxy()
    
    def get_proxy_dict(self, proxy: ProxyConfig) -> Dict[str, str]:
        """Convert proxy config to requests-compatible dictionary"""
        if proxy.username and proxy.password:
            proxy_url = f"http://{proxy.username}:{proxy.password}@{proxy.host}:{proxy.port}"
        else:
            proxy_url = f"http://{proxy.host}:{proxy.port}"
        
        return {
            "http": proxy_url,
            "https": proxy_url
        }
    
    def test_proxy(self, proxy: ProxyConfig, test_url: str = "https://httpbin.org/ip") -> bool:
        """Test if a proxy is working"""
        try:
            proxy_dict = self.get_proxy_dict(proxy)
            response = requests.get(test_url, proxies=proxy_dict, timeout=10)
            
            if response.status_code == 200:
                logging.info(f"Proxy {proxy.host} test successful")
                return True
            else:
                logging.warning(f"Proxy {proxy.host} test failed: {response.status_code}")
                return False
                
        except Exception as e:
            logging.error(f"Proxy {proxy.host} test error: {str(e)}")
            return False
    
    def get_country_specific_proxy(self, country: str) -> Optional[ProxyConfig]:
        """Get a proxy for a specific country"""
        country_proxies = [p for p in self.proxies if p.country.upper() == country.upper()]
        
        if country_proxies:
            return random.choice(country_proxies)
        
        logging.warning(f"No proxy found for country: {country}")
        return None
    
    def get_session_stats(self) -> Dict:
        """Get proxy usage statistics"""
        return {
            "total_proxies": len(self.proxies),
            "current_proxy": self.proxies[self.current_proxy_index].host if self.proxies else None,
            "proxy_failures": self.proxy_failures,
            "last_rotation": self.last_rotation,
            "uptime": time.time() - getattr(self, 'start_time', time.time())
        }


class IPRotationManager:
    """Advanced IP rotation with session management"""
    
    def __init__(self, proxy_manager: ProxyManager):
        self.proxy_manager = proxy_manager
        self.session_cookies = {}
        self.user_agents = self._load_user_agents()
        self.current_user_agent = random.choice(self.user_agents)
    
    def _load_user_agents(self) -> List[str]:
        """Load realistic user agents"""
        return [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/121.0"
        ]
    
    def get_browser_config(self) -> Dict:
        """Get browser configuration with current proxy and user agent"""
        proxy = self.proxy_manager.get_current_proxy()
        
        config = {
            "user_agent": self.current_user_agent,
            "viewport": {
                "width": random.randint(1200, 1920),
                "height": random.randint(800, 1080)
            },
            "locale": "en-US",
            "timezone": "America/New_York"
        }
        
        if proxy:
            config["proxy"] = {
                "server": f"http://{proxy.host}:{proxy.port}",
                "username": proxy.username,
                "password": proxy.password
            }
        
        return config
    
    def rotate_session(self):
        """Rotate both proxy and user agent for new session"""
        self.proxy_manager.rotate_proxy()
        self.current_user_agent = random.choice(self.user_agents)
        logging.info("Session rotated with new IP and user agent")
    
    def handle_rate_limit(self, retry_after: int = 60):
        """Handle rate limiting by waiting and rotating"""
        logging.warning(f"Rate limited, waiting {retry_after} seconds and rotating")
        time.sleep(retry_after)
        self.rotate_session()
    
    def simulate_human_behavior(self, min_delay: float = 1.0, max_delay: float = 3.0):
        """Add random delays to simulate human behavior"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)


# Proxy configuration examples
DEFAULT_PROXIES = [
    ProxyConfig("proxy1.example.com", 8080, "user1", "pass1", "AO", "residential"),
    ProxyConfig("proxy2.example.com", 8080, "user2", "pass2", "BR", "residential"),
    ProxyConfig("proxy3.example.com", 8080, "user3", "pass3", "PT", "residential"),
]