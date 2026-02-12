"""
HTML parser module using BeautifulSoup
Extracts college data from scraped HTML pages
"""
from bs4 import BeautifulSoup
from logger import get_logger
import config
import re


class CollegeDataParser:
    """Parses HTML and extracts college information"""
    
    def __init__(self):
        """Initialize the parser"""
        self.logger = get_logger()
    
    def parse_page(self, html_content):
        """
        Parse HTML page and extract all colleges
        
        Args:
            html_content: Raw HTML string
            
        Returns:
            list: List of college dictionaries
        """
        if not html_content:
            self.logger.warning("No HTML content to parse")
            return []
        
        try:
            # Try lxml first (faster), fall back to html.parser if not available
            try:
                soup = BeautifulSoup(html_content, 'lxml')
            except:
                soup = BeautifulSoup(html_content, 'html.parser')
            colleges = []
            
            # Find all college items based on selector
            college_items = soup.select(config.SELECTORS['college_item'])
            
            if not college_items:
                self.logger.warning(f"No college items found with selector: {config.SELECTORS['college_item']}")
                return []
            
            self.logger.debug(f"Found {len(college_items)} college items on page")
            
            # Extract data from each college item
            for idx, item in enumerate(college_items):
                try:
                    college_data = self._extract_college_data(item)
                    if college_data:
                        colleges.append(college_data)
                except Exception as e:
                    self.logger.error(f"Error parsing college item {idx}: {str(e)}")
                    continue
            
            self.logger.info(f"Successfully parsed {len(colleges)} colleges from page")
            return colleges
            
        except Exception as e:
            self.logger.error(f"Error parsing HTML page: {str(e)}")
            return []
    
    def _extract_college_data(self, college_element):
        """
        Extract data from a single college element (CollegeDunia specific)
        
        Args:
            college_element: BeautifulSoup element containing college info
            
        Returns:
            dict: College data dictionary
        """
        college_data = {}
        
        try:
            # Extract college name and URL
            # CollegeDunia format: <a class="college_name" href="/college/xxx"><h3>College Name, City</h3></a>
            # Find h3 first, then check if it's inside an <a> tag
            name_element = college_element.select_one('h3')
            if name_element:
                # Get college name and city from h3 text
                full_text = name_element.get_text(strip=True)
                parts = full_text.split(',')
                if len(parts) >= 2:
                    college_data['college_name'] = parts[0].strip()
                    college_data['city'] = parts[1].strip()
                else:
                    college_data['college_name'] = full_text
                    college_data['city'] = None
                
                # Now find the parent <a> tag containing this h3
                # Try to find parent a tag
                parent_a = name_element.find_parent('a')
                if parent_a and parent_a.get('href'):
                    href = parent_a.get('href')
                    # Make absolute URL if relative
                    if href.startswith('/'):
                        college_data['college_url'] = f'https://collegedunia.com{href}'
                    else:
                        college_data['college_url'] = href
                else:
                    # Fallback: look for any a tag with college_name class in the row
                    link_elem = college_element.select_one('a[class*="college_name"]')
                    if link_elem and link_elem.get('href'):
                        href = link_elem.get('href')
                        if href.startswith('/'):
                            college_data['college_url'] = f'https://collegedunia.com{href}'
                        else:
                            college_data['college_url'] = href
                    else:
                        college_data['college_url'] = None
            else:
                college_data['college_name'] = None
                college_data['city'] = None
                college_data['college_url'] = None
            
            # Extract full address/location
            # Look for location span or text containing city, state
            location_elements = college_element.select('span')
            full_location = None
            extracted_state = None
            
            # Common Indian states for detection
            indian_states = [
                'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh', 
                'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand', 
                'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 
                'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab', 
                'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura', 
                'Uttar Pradesh', 'Uttarakhand', 'West Bengal', 'Delhi', 
                'Jammu and Kashmir', 'Ladakh'
            ]
            
            for elem in location_elements:
                text = elem.get_text(strip=True)
                # Check if any state name is in the text
                for state in indian_states:
                    if state in text:
                        full_location = text
                        extracted_state = state
                        break
                if full_location:
                    break
            
            college_data['address'] = full_location if full_location else college_data.get('city', '')
            
            # State - use extracted state or fallback 
            college_data['state'] = extracted_state if extracted_state else 'Not Available'
            
            # Extract ranking
            # Look for ranking text like "#47th/500 in India for Engineering"
            ranking_text = None
            ranking_links = college_element.select('a')
            for link in ranking_links:
                link_text = link.get_text(strip=True)
                if 'th/' in link_text and 'India' in link_text and 'Engineering' in link_text:
                    ranking_text = link_text
                    break
            
            # Also check for ranking in plain text
            if not ranking_text:
                all_text = college_element.get_text()
                import re
                rank_match = re.search(r'#(\d+)(?:st|nd|rd|th)/\d+\s*(?:in\s*)?India', all_text)
                if rank_match:
                    ranking_text = rank_match.group(0)
            
            college_data['ranking'] = ranking_text if ranking_text else 'Not Available'
            
            # Validate that we have at least a college name
            if not college_data.get('college_name'):
                self.logger.warning("College name not found, skipping entry")
                return None
            
            return college_data
            
        except Exception as e:
            self.logger.error(f"Error extracting college data: {str(e)}")
            return None
    
    def _extract_text(self, element, selector):
        """
        Extract text from an element using a selector
        
        Args:
            element: Parent BeautifulSoup element
            selector: CSS selector string
            
        Returns:
            str: Extracted text or None
        """
        if not selector:
            return None
        
        try:
            found_element = element.select_one(selector)
            if found_element:
                text = found_element.get_text(strip=True)
                return text if text else None
            return None
        except Exception as e:
            self.logger.debug(f"Error extracting text with selector '{selector}': {str(e)}")
            return None
    
    def _extract_attribute(self, element, selector, attribute):
        """
        Extract an attribute value from an element
        
        Args:
            element: Parent BeautifulSoup element
            selector: CSS selector string
            attribute: Attribute name (e.g., 'href', 'src')
            
        Returns:
            str: Attribute value or None
        """
        if not selector:
            return None
        
        try:
            found_element = element.select_one(selector)
            if found_element:
                return found_element.get(attribute)
            return None
        except Exception as e:
            self.logger.debug(f"Error extracting attribute '{attribute}' with selector '{selector}': {str(e)}")
            return None
    
    def _parse_location(self, location_str):
        """
        Parse location string into city and state
        
        Args:
            location_str: Location string (e.g., "Mumbai, Maharashtra")
            
        Returns:
            tuple: (city, state)
        """
        if not location_str:
            return None, None
        
        try:
            # Try to split by comma
            parts = [part.strip() for part in location_str.split(',')]
            if len(parts) >= 2:
                return parts[0], parts[1]
            elif len(parts) == 1:
                return parts[0], None
            return None, None
        except Exception:
            return None, None
    
    def _parse_rating(self, rating_str):
        """
        Parse rating string to float
        
        Args:
            rating_str: Rating string (e.g., "4.5", "4.5/5")
            
        Returns:
            float: Rating value or None
        """
        if not rating_str:
            return None
        
        try:
            # Extract first number from string
            match = re.search(r'(\d+\.?\d*)', rating_str)
            if match:
                return float(match.group(1))
            return None
        except Exception:
            return None
    
    def _parse_fees(self, fees_str):
        """
        Parse fees string to number
        
        Args:
            fees_str: Fees string (e.g., "₹50,000", "$10,000", "50000")
            
        Returns:
            float: Fees amount or None
        """
        if not fees_str:
            return None
        
        try:
            # Remove currency symbols and commas, extract number
            cleaned = re.sub(r'[₹$,\s]', '', fees_str)
            match = re.search(r'(\d+\.?\d*)', cleaned)
            if match:
                return float(match.group(1))
            return None
        except Exception:
            return None
    
    def parse_college_detail_page(self, html_content):
        """
        Parse detailed college page (if scraping individual college pages)
        
        Args:
            html_content: Raw HTML string of detail page
            
        Returns:
            dict: Additional college details
        """
        # TODO: Implement if scraping individual college detail pages
        # This method can extract more detailed information
        # from dedicated college pages
        
        try:
            # Try lxml first (faster), fall back to html.parser if not available
            try:
                soup = BeautifulSoup(html_content, 'lxml')
            except:
                soup = BeautifulSoup(html_content, 'html.parser')
            details = {}
            
            # Extract additional details
            # details['full_description'] = ...
            # details['faculty_count'] = ...
            # details['placement_percentage'] = ...
            # etc.
            
            return details
            
        except Exception as e:
            self.logger.error(f"Error parsing detail page: {str(e)}")
            return {}
    
    def validate_college_data(self, college_data):
        """
        Validate that college data has required fields
        
        Args:
            college_data: Dictionary of college information
            
        Returns:
            bool: True if valid
        """
        required_fields = ['college_name']  # Minimum required field
        
        for field in required_fields:
            if not college_data.get(field):
                self.logger.warning(f"Missing required field: {field}")
                return False
        
        return True
