"""
Web scraper module using Selenium for dynamic JavaScript-rendered websites
Handles browser automation, page navigation, and HTML retrieval
"""
import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from logger import get_logger
import config


class CollegeScraper:
    """Handles web scraping using Selenium WebDriver"""
    
    def __init__(self):
        """Initialize the scraper with browser configuration"""
        self.logger = get_logger()
        self.driver = None
        self.wait = None
        self._setup_driver()
    
    def _setup_driver(self):
        """Configure and initialize Selenium WebDriver"""
        try:
            self.logger.info("Initializing Chrome WebDriver...")
            
            # Configure Chrome options
            chrome_options = Options()
            
            # Headless mode
            if config.BROWSER_CONFIG['headless']:
                chrome_options.add_argument('--headless=new')
            
            # Window size
            width, height = config.BROWSER_CONFIG['window_size']
            chrome_options.add_argument(f'--window-size={width},{height}')
            
            # User agent
            chrome_options.add_argument(f'user-agent={config.BROWSER_CONFIG["user_agent"]}')
            
            # Additional options for stability
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Try multiple methods to initialize driver
            driver_initialized = False
            
            # Method 1: Use webdriver-manager with chrome_type specified
            try:
                self.logger.info("Attempting to initialize driver with webdriver-manager...")
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                driver_initialized = True
                self.logger.info("WebDriver initialized successfully with webdriver-manager")
            except Exception as e:
                self.logger.warning(f"webdriver-manager failed: {str(e)}")
            
            # Method 2: Try without service (let Selenium find Chrome automatically)
            if not driver_initialized:
                try:
                    self.logger.info("Attempting to initialize driver without service...")
                    self.driver = webdriver.Chrome(options=chrome_options)
                    driver_initialized = True
                    self.logger.info("WebDriver initialized successfully without service")
                except Exception as e:
                    self.logger.warning(f"Direct Chrome initialization failed: {str(e)}")
            
            # Method 3: Try with explicit chromedriver path
            if not driver_initialized:
                import os
                import shutil
                chromedriver_path = shutil.which("chromedriver")
                if chromedriver_path:
                    try:
                        self.logger.info(f"Attempting to use chromedriver from PATH: {chromedriver_path}")
                        service = Service(chromedriver_path)
                        self.driver = webdriver.Chrome(service=service, options=chrome_options)
                        driver_initialized = True
                        self.logger.info("WebDriver initialized successfully with system chromedriver")
                    except Exception as e:
                        self.logger.warning(f"System chromedriver failed: {str(e)}")
            
            if not driver_initialized:
                raise Exception(
                    "Failed to initialize Chrome WebDriver. "
                    "Please ensure Chrome browser is installed and updated. "
                    "You may need to manually install ChromeDriver from: "
                    "https://chromedriver.chromium.org/"
                )
            
            # Set timeouts
            self.driver.set_page_load_timeout(config.TIMING['page_load_timeout'])
            self.driver.implicitly_wait(config.TIMING['implicit_wait'])
            
            # Initialize explicit wait
            self.wait = WebDriverWait(self.driver, config.TIMING['implicit_wait'])
            
        except Exception as e:
            self.logger.error(f"Failed to initialize WebDriver: {str(e)}")
            raise
    
    def navigate_to_url(self, url, retry_count=0):
        """
        Navigate to a URL with retry logic
        
        Args:
            url: Target URL
            retry_count: Current retry attempt
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.logger.debug(f"Navigating to: {url}")
            self.driver.get(url)
            
            # Wait for page to load (can be customized based on website)
            time.sleep(random.uniform(
                config.TIMING['min_delay'],
                config.TIMING['max_delay']
            ))
            
            self.logger.debug(f"Successfully loaded: {url}")
            return True
            
        except TimeoutException:
            if retry_count < config.RETRY_CONFIG['max_retries']:
                wait_time = config.RETRY_CONFIG['backoff_factor'] ** retry_count
                self.logger.warning(f"Page load timeout. Retrying in {wait_time}s... (Attempt {retry_count + 1})")
                time.sleep(wait_time)
                return self.navigate_to_url(url, retry_count + 1)
            else:
                self.logger.error(f"Failed to load URL after {config.RETRY_CONFIG['max_retries']} attempts: {url}")
                return False
                
        except WebDriverException as e:
            self.logger.error(f"WebDriver error while navigating to {url}: {str(e)}")
            # Try to recover by reinitializing driver
            self._recover_driver()
            return False
    
    def get_page_source(self):
        """
        Get current page HTML source
        
        Returns:
            str: Page HTML source
        """
        try:
            return self.driver.page_source
        except Exception as e:
            self.logger.error(f"Failed to get page source: {str(e)}")
            return None
    
    def scroll_to_bottom(self, pause_time=None):
        """
        Scroll to bottom of page (useful for lazy-loaded content)
        
        Args:
            pause_time: Time to pause after scrolling (uses config if None)
        """
        if pause_time is None:
            pause_time = config.TIMING['scroll_pause']
        
        try:
            # Get initial height
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            
            while True:
                # Scroll down to bottom
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                
                # Wait for page to load
                time.sleep(pause_time)
                
                # Calculate new height and compare
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height
                
            self.logger.debug("Scrolled to bottom of page")
            
        except Exception as e:
            self.logger.error(f"Error while scrolling: {str(e)}")
    
    def wait_for_element(self, selector, by=By.CSS_SELECTOR, timeout=None):
        """
        Wait for an element to be present
        
        Args:
            selector: Element selector
            by: Selenium By type (CSS_SELECTOR, XPATH, ID, etc.)
            timeout: Custom timeout (uses config if None)
            
        Returns:
            WebElement or None
        """
        if timeout is None:
            timeout = config.TIMING['implicit_wait']
        
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, selector))
            )
            return element
        except TimeoutException:
            self.logger.warning(f"Element not found within {timeout}s: {selector}")
            return None
    
    def click_element(self, selector, by=By.CSS_SELECTOR):
        """
        Click on an element
        
        Args:
            selector: Element selector
            by: Selenium By type
            
        Returns:
            bool: True if successful
        """
        try:
            element = self.wait_for_element(selector, by)
            if element:
                element.click()
                time.sleep(random.uniform(0.5, 1.5))  # Brief pause after click
                return True
            return False
        except Exception as e:
            self.logger.error(f"Failed to click element {selector}: {str(e)}")
            return False
    
    def input_text(self, selector, text, by=By.CSS_SELECTOR):
        """
        Input text into an element
        
        Args:
            selector: Element selector
            text: Text to input
            by: Selenium By type
            
        Returns:
            bool: True if successful
        """
        try:
            element = self.wait_for_element(selector, by)
            if element:
                element.clear()
                element.send_keys(text)
                time.sleep(random.uniform(0.3, 0.8))
                return True
            return False
        except Exception as e:
            self.logger.error(f"Failed to input text into {selector}: {str(e)}")
            return False
    
    def apply_website_filters(self, filters):
        """
        Apply filters on the website interface (if applicable)
        
        Args:
            filters: Dictionary of filter criteria from config
            
        Returns:
            bool: True if filters applied successfully
        """
        # TODO: Implement based on actual website structure
        # This is a placeholder - customize based on target website
        
        self.logger.info("Applying filters on website...")
        
        try:
            # Example: Select location
            if filters.get('locations') and config.SELECTORS.get('location_dropdown'):
                # Implementation depends on website structure
                pass
            
            # Example: Select course
            if filters.get('courses') and config.SELECTORS.get('course_dropdown'):
                # Implementation depends on website structure
                pass
            
            # Example: Set fees range
            if filters.get('fees_range'):
                if config.SELECTORS.get('fees_min_input'):
                    self.input_text(
                        config.SELECTORS['fees_min_input'],
                        str(filters['fees_range']['min'])
                    )
                if config.SELECTORS.get('fees_max_input'):
                    self.input_text(
                        config.SELECTORS['fees_max_input'],
                        str(filters['fees_range']['max'])
                    )
            
            # Click apply filters button
            if config.SELECTORS.get('filter_button'):
                self.click_element(config.SELECTORS['filter_button'])
            
            self.logger.info("Filters applied successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to apply filters: {str(e)}")
            return False
    
    def handle_pagination(self):
        """
        Handle pagination or "Load More" functionality
        
        Returns:
            bool: True if more pages available
        """
        try:
            # Check for "Next" button
            if config.SELECTORS.get('next_button'):
                next_btn = self.wait_for_element(config.SELECTORS['next_button'], timeout=3)
                if next_btn and next_btn.is_enabled():
                    next_btn.click()
                    time.sleep(config.TIMING['scroll_pause'])
                    return True
            
            # Check for "Load More" button
            if config.SELECTORS.get('load_more_button'):
                load_more = self.wait_for_element(config.SELECTORS['load_more_button'], timeout=3)
                if load_more and load_more.is_enabled():
                    load_more.click()
                    time.sleep(config.TIMING['scroll_pause'])
                    return True
            
            return False
            
        except Exception as e:
            self.logger.debug(f"No more pages to load: {str(e)}")
            return False
    
    def _recover_driver(self):
        """Attempt to recover from driver crash by reinitializing"""
        try:
            self.logger.warning("Attempting to recover WebDriver...")
            if self.driver:
                self.driver.quit()
            self._setup_driver()
            self.logger.info("WebDriver recovered successfully")
        except Exception as e:
            self.logger.error(f"Failed to recover WebDriver: {str(e)}")
            raise
    
    def close(self):
        """Clean up and close the browser"""
        try:
            if self.driver:
                self.logger.info("Closing WebDriver...")
                self.driver.quit()
                self.logger.info("WebDriver closed successfully")
        except Exception as e:
            self.logger.error(f"Error closing WebDriver: {str(e)}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
