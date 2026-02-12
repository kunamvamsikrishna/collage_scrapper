"""
Configuration file for college scraper
Update these settings based on the target website and filtering requirements
"""

# ============================================================================
# WEBSITE CONFIGURATION
# ============================================================================

# Base URL template for CollegeDunia engineering colleges listing
# {state} will be replaced with state name (lowercase, hyphenated)
BASE_URL_TEMPLATE = "https://collegedunia.com/engineering/{state}/private-colleges"

# Current BASE_URL (will be updated per state during scraping)
BASE_URL = "https://collegedunia.com/engineering/maharashtra/private-colleges"

# Indian states to scrape (URL format: lowercase with hyphens)
STATES = [
    'andhra-pradesh',
    'arunachal-pradesh-colleges',
    'assam',
    'bihar',
    'chhattisgarh',
    'goa',
    'gujarat',
    'haryana',
    'himachal-pradesh',
    'jharkhand',
    'karnataka',
    'kerala',
    'madhya-pradesh',
    'maharashtra',
    'manipur',
    'meghalaya',
    'mizoram',
    'nagaland',
    'odisha',
    'punjab',
    'rajasthan',
    'sikkim',
    'tamil-nadu',
    'telangana',
    'tripura',
    'uttar-pradesh',
    'uttarakhand',
    'west-bengal',
    'delhi',
    'jammu-and-kashmir',
    'ladakh'
]

# Selectors for navigating and interacting with the website
# CollegeDunia specific selectors
SELECTORS = {
    # Main college listing container
    'college_list': 'tbody',
    'college_item': 'tr',
    
    # Individual college detail elements
    'college_name': 'h3',  # College name in h3 tag
    'college_location': 'span',  # Location text
    'college_ranking': 'a[href*="for Engineering"]',  # Ranking link
    'ranking_text': '.jsx-1658906392',  # Alternative ranking selector
    
    # Not needed for our extraction
    'college_rating': None,
    'college_fees': None,
    'college_courses': None,
    'college_website': None,
    
    # Filter elements (already filtered in URL)
    'filter_button': None,
    'location_dropdown': None,
    'course_dropdown': None,
    
    # Pagination/Load more (CollegeDunia uses infinite scroll or pagination)
    'next_button': 'a[rel="next"]',
    'load_more_button': '.btn-load-more',
}

# ============================================================================
# FILTER CONFIGURATION
# ============================================================================

# Define your filters here
# Set to None or empty list/dict to disable a filter
# Note: URL already filters for Maharashtra + Private + Engineering
FILTERS = {
    # No additional filters needed - URL already filtered
    # The URL contains: Maharashtra + Private colleges + Engineering
    'locations': None,  # Already filtered to Maharashtra
    'courses': None,
    'fees_range': None,
    'min_rating': None,
    'university_type': None,  # Already filtered to Private
}

# ============================================================================
# SCRAPING CONFIGURATION
# ============================================================================

# Browser settings
BROWSER_CONFIG = {
    'headless': False,  # Run with GUI initially for debugging (change to True later)
    'window_size': (1920, 1080),  # Browser window size
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
}

# Timing settings (in seconds)
TIMING = {
    'page_load_timeout': 45,  # Max time to wait for page load (CollegeDunia can be slow)
    'implicit_wait': 15,  # Implicit wait for elements
    'min_delay': 2,  # Minimum delay between requests (be respectful)
    'max_delay': 4,  # Maximum delay between requests
    'scroll_pause': 3,  # Pause after scrolling (for lazy loading)
}

# Retry settings
RETRY_CONFIG = {
    'max_retries': 3,  # Maximum number of retry attempts
    'backoff_factor': 2,  # Exponential backoff multiplier
    'retry_status_codes': [500, 502, 503, 504],  # HTTP codes to retry
}

# ============================================================================
# DATA FIELDS CONFIGURATION
# ============================================================================

# Define which fields to extract from each college
# These will become Excel column headers
# User requested: name, address, ranking, state, link
DATA_FIELDS = [
    'college_name',      # College name
    'college_url',       # College page URL on CollegeDunia
    'address',           # Full address/location
    'city',              # City (parsed from location)
    'state',             # State (extracted from location)
    'scraped_state',     # State filter used for scraping
    'ranking',           # CollegeDunia ranking
]

# ============================================================================
# CACHE & CHECKPOINT CONFIGURATION
# ============================================================================

CACHE_CONFIG = {
    'enabled': True,  # Enable caching and resume functionality
    'checkpoint_interval': 50,  # Save progress every N colleges
    'cache_file': 'cache/scraping_progress.json',  # Cache file path
    'clear_cache_on_start': False,  # Clear existing cache on startup
}

# ============================================================================
# OUTPUT CONFIGURATION
# ============================================================================

OUTPUT_CONFIG = {
    'output_dir': 'output',
    'filename_prefix': 'colleges',  # Will be: colleges_YYYYMMDD_HHMMSS.xlsx
    'include_summary_sheet': True,  # Add a summary statistics sheet
    'include_timestamp': True,  # Add timestamp column
}

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOG_CONFIG = {
    'log_dir': 'logs',
    'log_level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
}

# ============================================================================
# ADVANCED SETTINGS
# ============================================================================

ADVANCED = {
    'max_colleges': None,  # Limit scraping to N colleges (None for unlimited)
    'use_proxy': False,  # Enable proxy support
    'proxy_list': [],  # List of proxy servers
    'rotate_user_agents': False,  # Rotate user agents
    'save_html': False,  # Save raw HTML for debugging
    'parallel_scraping': False,  # Enable parallel scraping (experimental)
}
