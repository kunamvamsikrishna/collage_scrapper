# College Details Web Scraper

A comprehensive Python-based web scraping application designed to automatically extract private engineering college information from CollegeDunia across all Indian states and export the data to organized Excel files.

## 📋 Purpose

This application automates the collection of engineering college data from CollegeDunia website, processing multiple states in parallel to create individual Excel files for each state. It's designed for:
- **Educational Consultants** - Quick access to college databases by state
- **Students & Parents** - Research and comparison of engineering colleges
- **Data Analysts** - Bulk collection of educational institution data
- **Market Research** - Analysis of private engineering education landscape

**Target Website:** CollegeDunia (https://collegedunia.com/)  
**Scope:** Private Engineering Colleges across 31 Indian States  
**Data Extracted:** College Name, College URL, Address, City, State, Scraped State, Ranking

## ✨ Key Features

### Core Functionality
- ✅ **Multi-State Scraping** - Automatically processes all 31 Indian states
- ✅ **State-Specific Files** - Creates separate Excel file per state (e.g., `maharashtra_colleges.xlsx`)
- ✅ **Dynamic Content Handling** - Uses Selenium to handle JavaScript-rendered pages
- ✅ **URL Extraction** - Captures and stores college profile links
- ✅ **Pagination Support** - Automatically navigates through multiple pages per state

### Data Management
- ✅ **Excel Export** - Clean, formatted data with multiple sheets (Colleges + Summary)
- ✅ **Auto-Column Sizing** - Optimized column widths for readability
- ✅ **Data Validation** - Filters and validates extracted information
- ✅ **Progress Tracking** - Real-time logging and state-by-state progress monitoring
- ✅ **Resume Capability** - Checkpoint system to resume interrupted scraping

### Reliability & Performance
- ✅ **Error Handling** - Robust retry logic and graceful error recovery
- ✅ **3-Tier Driver Initialization** - Multiple fallback methods for ChromeDriver setup
- ✅ **Scroll Detection** - Handles lazy-loaded content automatically
- ✅ **Rate Limiting** - Configurable delays to respect server resources
- ✅ **Comprehensive Logging** - Detailed logs with timestamps for debugging

## 📦 Required Packages and Their Purpose

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| **selenium** | 4.18.1 | Browser automation for handling JavaScript-rendered pages |
| **beautifulsoup4** | 4.12.3 | HTML parsing and data extraction from DOM elements |
| **pandas** | 2.2.0 | DataFrame operations and Excel file generation |
| **openpyxl** | 3.1.2 | Excel file writing engine (used by pandas) |
| **webdriver-manager** | 4.0.2 | Automatic ChromeDriver version management |

### Package Details

**1. Selenium WebDriver**
- **Purpose:** Controls Chrome browser programmatically
- **Use Case:** Loads JavaScript-heavy CollegeDunia pages that don't work with simple HTTP requests
- **Key Features:** Page navigation, scroll handling, wait conditions, pagination clicking
- **Why Needed:** CollegeDunia uses JavaScript to render college listings dynamically

**2. BeautifulSoup4**
- **Purpose:** Parses HTML and extracts data using CSS selectors
- **Use Case:** Finds college names, addresses, rankings from loaded page HTML
- **Key Features:** CSS selector support, tree traversal, text extraction
- **Parser Used:** `html.parser` (built-in Python parser as lxml-free alternative)

**3. Pandas**
- **Purpose:** Data manipulation and Excel export
- **Use Case:** Organizes college data into structured tables and exports to XLSX format
- **Key Features:** DataFrame creation, column reordering, Excel writing with multiple sheets

**4. OpenPyXL**
- **Purpose:** Low-level Excel file operations
- **Use Case:** Backend engine for pandas Excel export, enables column width adjustment
- **Key Features:** `.xlsx` format support, sheet manipulation, cell formatting

**5. WebDriver-Manager**
- **Purpose:** Automatic ChromeDriver installation and version matching
- **Use Case:** Ensures correct ChromeDriver version matches installed Chrome browser
- **Key Features:** Auto-download, caching, cross-platform support

### Installation Methods

**Fast Installation (Using UV - Recommended):**
```bash
# UV is a fast Python package installer (10-100x faster than pip)
install.bat
```

**Manual Installation:**
```bash
pip install selenium==4.18.1 beautifulsoup4==4.12.3 pandas==2.2.0 openpyxl==3.1.2 webdriver-manager==4.0.2
```

## 🏗️ High-Level Architecture

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                               │
│                  (Orchestration Layer)                       │
│  • Multi-state loop control                                 │
│  • Component initialization                                 │
│  • Progress tracking & summary                              │
└────────────┬────────────────────────────────────────────────┘
             │
             ├──────────┬──────────┬──────────┬──────────┬─────
             │          │          │          │          │
        ┌────▼───┐ ┌────▼───┐ ┌───▼────┐ ┌───▼────┐ ┌──▼────┐
        │scraper │ │parser  │ │filters │ │exporter│ │logger │
        │  .py   │ │  .py   │ │  .py   │ │  .py   │ │  .py  │
        └────┬───┘ └────┬───┘ └───┬────┘ └───┬────┘ └──┬────┘
             │          │          │          │          │
    ┌────────▼──────────▼──────────▼──────────▼──────────▼────┐
    │                      config.py                           │
    │            (Central Configuration Store)                 │
    │  • URLs, selectors, filters, states list                │
    └──────────────────────────────────────────────────────────┘
```

### Module Breakdown

**1. config.py** - Configuration Hub
- Stores all URLs, CSS selectors, state lists
- Defines data fields and filters
- Contains browser settings and logging config

**2. main.py** - Application Orchestrator
- Entry point for the application
- Manages multi-state scraping loop
- Coordinates all modules
- Tracks overall progress and generates summary

**3. scraper.py** - Browser Automation
- Controls Selenium WebDriver
- Handles page loading and scrolling
- Manages pagination navigation
- Retrieves HTML content

**4. parser.py** - Data Extraction
- Parses HTML using BeautifulSoup
- Extracts college details via CSS selectors
- Cleans and structures data
- Handles dynamic state detection

**5. filters.py** - Data Filtering
- Validates scraped data
- Applies location/course/ranking filters
- Removes duplicates
- Ensures data quality

**6. exporter.py** - Excel Generation
- Converts data to pandas DataFrame
- Creates multi-sheet Excel files
- Formats columns and adjusts widths
- Adds summary statistics

**7. logger.py** - Logging System
- Creates timestamped log files
- Records all operations and errors
- Provides debug information
- Tracks execution flow

## 🔄 Detailed Execution Flow

### Complete Function Call Chain

```
main() execution starts
│
├─ 1. Configuration Loading
│   ├─ Read config.STATES list (31 states)
│   └─ Initialize counters and summary list
│
├─ 2. State Loop (repeats for each state)
│   │
│   ├─ 2.1 URL Update
│   │    Input: state = 'maharashtra'
│   │    Process: config.BASE_URL = BASE_URL_TEMPLATE.format(state='maharashtra')
│   │    Output: "https://collegedunia.com/engineering/maharashtra/private-colleges"
│   │
│   ├─ 2.2 CollegeScraperApp Initialization
│   │    ├─ init_logger() → Creates logs/scraper_YYYYMMDD_HHMMSS.log
│   │    ├─ CollegeDataParser() → Initializes parser instance
│   │    ├─ FilterEngine() → Loads filter rules from config
│   │    └─ ExcelExporter() → Prepares exporter with output directory
│   │
│   ├─ 2.3 app.run() - Main Scraping Orchestration
│   │    │
│   │    ├─ 2.3.1 CollegeScraper Initialization
│   │    │    ├─ _setup_driver()
│   │    │    │    Input: config.BROWSER_CONFIG
│   │    │    │    Process: 
│   │    │    │    │  • Try Method 1: webdriver-manager (ChromeDriverManager)
│   │    │    │    │  • Try Method 2: Direct Chrome initialization
│   │    │    │    │  • Try Method 3: System ChromeDriver from PATH
│   │    │    │    Output: self.driver (Selenium WebDriver instance)
│   │    │    │    Config: headless=True, window_size=(1920,1080)
│   │    │    │
│   │    │    └─ WebDriverWait initialization with 10s timeout
│   │    │
│   │    ├─ 2.3.2 navigate_to_url()
│   │    │    Input: url = config.BASE_URL
│   │    │    Process: 
│   │    │    │  1. driver.get(url)
│   │    │    │  2. Wait for page load (WebDriverWait)
│   │    │    │  3. Verify college elements present
│   │    │    Output: True if loaded successfully, False otherwise
│   │    │
│   │    ├─ 2.3.3 _scrape_all_pages() Loop
│   │    │    │
│   │    │    ├─ For each page (page_num = 1, 2, 3...):
│   │    │    │
│   │    │    ├─ scroll_to_bottom()
│   │    │    │    Input: None
│   │    │    │    Process:
│   │    │    │    │  1. Get current scroll height
│   │    │    │    │  2. Scroll down by 500px increments
│   │    │    │    │  3. Wait 0.5s for lazy loading
│   │    │    │    │  4. Repeat until no more content loads
│   │    │    │    Output: Full page content loaded
│   │    │    │
│   │    │    ├─ get_page_source()
│   │    │    │    Input: None
│   │    │    │    Process: driver.page_source
│   │    │    │    Output: Raw HTML string (200KB-500KB typical)
│   │    │    │
│   │    │    ├─ parse_page()
│   │    │    │    Input: html_content (String)
│   │    │    │    Process:
│   │    │    │    │  1. Create BeautifulSoup(html_content, 'html.parser')
│   │    │    │    │  2. soup.select(config.SELECTORS['college_item'])
│   │    │    │    │     → Finds: <div class="jsx-..."> elements
│   │    │    │    │  3. For each college_element:
│   │    │    │    │     ├─ _extract_college_data()
│   │    │    │    │     │    Input: college_element (BeautifulSoup Tag)
│   │    │    │    │     │    Process:
│   │    │    │    │     │    │  • Find <h3> tag → Extract name & city
│   │    │    │    │     │    │  • Get parent <a> tag → Extract href
│   │    │    │    │     │    │  • Make absolute URL
│   │    │    │    │     │    │  • Extract location → Parse state
│   │    │    │    │     │    │  • Extract ranking text
│   │    │    │    │     │    Output: {
│   │    │    │    │     │             'college_name': 'DIAT Pune',
│   │    │    │    │     │             'college_url': 'https://...',
│   │    │    │    │     │             'city': 'Pune',
│   │    │    │    │     │             'state': 'Maharashtra',
│   │    │    │    │     │             'address': 'Pune, Maharashtra',
│   │    │    │    │     │             'ranking': '#47th/500'
│   │    │    │    │     │           }
│   │    │    │    │     └─ Append to colleges list
│   │    │    │    Output: List[dict] (30-50 colleges per page typical)
│   │    │    │
│   │    │    ├─ all_colleges.extend(colleges)
│   │    │    │    Input: colleges (List of dicts)
│   │    │    │    Output: Accumulated list grows
│   │    │    │
│   │    │    ├─ handle_pagination()
│   │    │    │    Input: None
│   │    │    │    Process:
│   │    │    │    │  1. Find next button: soup.select('a[rel="next"]')
│   │    │    │    │  2. Click next page
│   │    │    │    │  3. Wait for new content to load
│   │    │    │    Output: True if next page exists, False if last page
│   │    │    │
│   │    │    └─ Continue until handle_pagination() returns False
│   │    │
│   │    ├─ 2.3.4 apply_filters()
│   │    │    Input: all_colleges (List[dict])
│   │    │    Process:
│   │    │    │  • Check location filters (state, city)
│   │    │    │  • Check course filters (if configured)
│   │    │    │  • Check fees range (if configured)
│   │    │    │  • Remove duplicates by college_name
│   │    │    Output: filtered_colleges (List[dict])
│   │    │
│   │    └─ _calculate_statistics()
│   │         Input: filtered_colleges
│   │         Output: {
│   │                   'total_scraped': 330,
│   │                   'total_exported': 330,
│   │                   'scraping_date': '2026-02-11',
│   │                   'duration': '2m 15s'
│   │                 }
│   │
│   ├─ 2.4 Add scraped_state field
│   │    Input: app.all_colleges, state_name='Maharashtra'
│   │    Process: For each college: college['scraped_state'] = state_name
│   │    Output: Updated college dicts with state tracking
│   │
│   ├─ 2.5 export_to_excel()
│   │    Input:
│   │    │  • colleges: List[dict]
│   │    │  • filename: 'maharashtra_colleges.xlsx'
│   │    Process:
│   │    │  1. Create pandas DataFrame
│   │    │  2. Reorder columns per DATA_FIELDS config
│   │    │  3. Add timestamp column
│   │    │  4. Create ExcelWriter with openpyxl engine
│   │    │  5. Write 'Colleges' sheet
│   │    │  6. Write 'Summary' sheet with statistics
│   │    │  7. Auto-adjust column widths
│   │    │  8. Save file to output/maharashtra_colleges.xlsx
│   │    Output: 'output/maharashtra_colleges.xlsx' saved successfully
│   │
│   ├─ 2.6 Update Summary
│   │    state_summary.append({
│   │      'state': 'Maharashtra',
│   │      'colleges': 330,
│   │      'file': 'output/maharashtra_colleges.xlsx'
│   │    })
│   │
│   └─ Repeat for next state (Karnataka, Andhra Pradesh, etc.)
│
└─ 3. Display Final Summary
     Input: state_summary list
     Output: Formatted table showing:
             ═══════════════════════════════════════════
             State Name       Colleges → Filename
             ═══════════════════════════════════════════
             Maharashtra         330  → output/maharashtra_colleges.xlsx
             Karnataka           280  → output/karnataka_colleges.xlsx
             ...
```

### Function Details by Module

#### 1. scraper.py - CollegeScraper Class

**__init__()**
- **Input:** None
- **Process:** Initializes logger, calls _setup_driver()
- **Output:** Configured scraper instance with active WebDriver

**_setup_driver()**
- **Input:** config.BROWSER_CONFIG
- **Process:** 3-tier fallback for driver initialization
- **Output:** self.driver (WebDriver), self.wait (WebDriverWait)
- **Error Handling:** Logs warnings and tries next method if one fails

**navigate_to_url(url)**
- **Input:** url (string) - Target webpage URL
- **Process:** Navigates browser, waits for page elements
- **Output:** Boolean - True if successful, False otherwise
- **Side Effects:** Updates current page in browser

**scroll_to_bottom()**
- **Input:** None
- **Process:** JavaScript scroll commands, monitors height changes
- **Output:** None (page fully scrolled)
- **Timing:** 0.5s delays between scrolls

**get_page_source()**
- **Input:** None
- **Process:** driver.page_source extraction
- **Output:** HTML string (200KB-1MB typical)

**handle_pagination()**
- **Input:** None
- **Process:** Finds and clicks next button, waits for load
- **Output:** Boolean - True if navigated, False if no next page

**close()**
- **Input:** None
- **Process:** driver.quit()
- **Output:** None (browser closed, resources freed)

#### 2. parser.py - CollegeDataParser Class

**parse_page(html_content)**
- **Input:** html_content (string) - Raw HTML
- **Process:** Creates BeautifulSoup, finds college items, extracts each
- **Output:** List[dict] - List of college dictionaries
- **Logging:** Logs count of items found and successfully parsed

**_extract_college_data(college_element)**
- **Input:** college_element (BeautifulSoup Tag) - Single college div
- **Process:**
  - Finds h3 → Extracts name, city
  - Gets parent <a> → Extracts href URL
  - Finds location div → Extracts full address
  - Parses state from location using indian_states list
  - Finds ranking span → Extracts ranking text
- **Output:** dict - College data dictionary
- **Example Output:**
```python
{
  'college_name': 'Defence Institute of Advanced Technology',
  'college_url': 'https://collegedunia.com/university/25693-...',
  'city': 'Pune',
  'state': 'Maharashtra',
  'address': 'Pune, Maharashtra',
  'ranking': '#47th/500 in India'
}
```

#### 3. filters.py - FilterEngine Class

**apply_filters(colleges)**
- **Input:** colleges (List[dict]) - All scraped colleges
- **Process:** Iterates through list, applies _passes_all_filters() to each
- **Output:** List[dict] - Filtered college list
- **Logging:** Reports count of colleges passed vs removed

**_passes_all_filters(college)**
- **Input:** college (dict) - Single college data
- **Process:** Checks location, course, fees, rating filters
- **Output:** Boolean - True if passes all filters
- **Filter Checks:**
  - Location: matches config.FILTERS['location']
  - Course: matches config.FILTERS['course']
  - Fees: within config.FILTERS['fees_range']
  - Rating: >= config.FILTERS['min_rating']

#### 4. exporter.py - ExcelExporter Class

**export_to_excel(colleges, filename)**
- **Input:**
  - colleges: List[dict] - College data to export
  - filename: str - Excel filename (e.g., 'maharashtra_colleges.xlsx')
- **Process:**
  1. Create DataFrame: `pd.DataFrame(colleges)`
  2. Add timestamp column
  3. Reorder columns per config.DATA_FIELDS
  4. Create ExcelWriter with openpyxl engine
  5. Write 'Colleges' sheet: `df.to_excel(writer, sheet_name='Colleges')`
  6. Write 'Summary' sheet with statistics
  7. Auto-adjust column widths using openpyxl
- **Output:** String - Full filepath of created Excel file
- **File Location:** `output/maharashtra_colleges.xlsx`

**_adjust_column_widths(writer, df, sheet_name)**
- **Input:** 
  - writer: ExcelWriter object
  - df: DataFrame with data
  - sheet_name: Name of sheet to adjust
- **Process:** 
  - Calculates max width per column
  - Sets column.width property via openpyxl
- **Output:** None (modifies Excel file in-place)

#### 5. main.py - CollegeScraperApp Class

**run()**
- **Input:** None (uses self state and config)
- **Process:** Orchestrates entire scraping workflow
- **Output:** None (side effects: creates Excel files, logs)
- **Flow:**
  1. Display configuration
  2. Check cached progress
  3. Initialize scraper
  4. Navigate to URL
  5. Call _scrape_all_pages()
  6. Apply filters
  7. Export to Excel
  8. Display summary

**_scrape_all_pages()**
- **Input:** None
- **Process:** 
  - Loop through pages (page_num = 1, 2, 3...)
  - Scroll, get HTML, parse, extend all_colleges list
  - Handle pagination until no more pages
- **Output:** None (populates self.all_colleges)
- **Checkpoint:** Saves progress every N colleges

**_save_checkpoint()**
- **Input:** None
- **Process:** Writes JSON cache file with current progress
- **Output:** cache/scraping_cache.json
- **Data Saved:** timestamp, scraped_count, colleges, error_count

**_load_checkpoint()**
- **Input:** None (reads from cache file)
- **Process:** Loads JSON cache and restores state
- **Output:** None (restores self.all_colleges, self.scraped_count)

## 🚀 Quick Start

## 🚀 Quick Start

### 1. Install Dependencies

**Option A: Using Batch File (Recommended - Uses UV)**
```bash
# One-click installation
install.bat
```

**Option B: Manual Installation with UV (Faster)**
```bash
# Install UV first
pip install uv

# Install all packages with UV (10-100x faster than pip)
uv pip install -r requirements.txt
```

**Option C: Traditional pip**
```bash
pip install -r requirements.txt
```

### 2. Test the Scraper

Before running the full scraper, test with specific states:

**Option A: Test with 2 states (Maharashtra + Karnataka)**
```bash
python test_multistate.py
```

**Option B: Test with first page only (single state)**
```bash
python test_scraper.py
```

**What happens during test:**
- ✓ Initializes ChromeDriver
- ✓ Scrapes the first page
- ✓ Shows the first 5 colleges found
- ✓ Creates test Excel file in `output/` folder
- ✓ Verifies all components working

### 3. Run Full Multi-State Scraper

**Option A: Using batch file**
```bash
run.bat
```

**Option B: Direct Python execution**
```bash
python main.py
```

**What happens:**
- Processes all 31 Indian states sequentially
- Creates separate Excel file per state
- Saves each state immediately (safe to interrupt)
- Shows progress summary at the end

**Expected Duration:** 2-4 hours for all 31 states (depends on network speed and page load times)

### 4. Check Results

**Excel Files (One per state):**
```
output/
├── andhra-pradesh_colleges.xlsx      (250-350 colleges)
├── maharashtra_colleges.xlsx         (300-400 colleges)
├── karnataka_colleges.xlsx           (280-350 colleges)
├── tamil-nadu_colleges.xlsx          (320-400 colleges)
└── ... (31 files total)
```

**Log Files:**
```
logs/
└── scraper_20260211_174530.log       (Detailed execution log)
```

## 📊 Output Format Examples

### Excel File Structure

Each state generates an Excel file with **2 sheets**:

#### Sheet 1: Colleges (Main Data)

| college_name | college_url | address | city | state | scraped_state | ranking |
|-------------|-------------|---------|------|-------|---------------|---------|
| Defence Institute of Advanced Technology | https://collegedunia.com/university/25693-defence-institute-of-advanced-technology-diat-pune | Pune, Maharashtra | Pune | Maharashtra | Maharashtra | #47th/500 in India |
| Pune Institute of Computer Technology | https://collegedunia.com/college/31-pune-institute-of-computer-technology-pict-pune | Pune, Maharashtra | Pune | Maharashtra | Maharashtra | #119th/500 in India |
| College of Engineering Pune | https://collegedunia.com/college/30-college-of-engineering-pune-coep | Pune, Maharashtra | Pune | Maharashtra | Maharashtra | #82th/500 in India |

**Field Descriptions:**
- `college_name`: Official college name
- `college_url`: Direct link to college profile on CollegeDunia
- `address`: Full address string
- `city`: Extracted city name
- `state`: Estado detected from location
- `scraped_state`: State filter applied during scraping
- `ranking`: National ranking position (e.g., "#47th/500 in India")

#### Sheet 2: Summary (Statistics)

| Metric | Value |
|--------|-------|
| Scraping Date | 2026-02-11 |
| Total Colleges Scraped | 330 |
| Total Colleges Exported | 330 |
| Scraping Duration | 8m 45s |
| State | Maharashtra |

### Console Output Example

```
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║           College Details Web Scraper - ALL STATES            ║
║           Version 2.0                                         ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝

Scraping 31 Indian states for private engineering colleges...

Each state will be saved to a separate Excel file.

══════════════════════════════════════════════════════════════════
[1/31] Processing: Maharashtra
══════════════════════════════════════════════════════════════════
URL: https://collegedunia.com/engineering/maharashtra/private-colleges
Scraping page 1...
Found 30 colleges on page 1
Total scraped so far: 30
Scraping page 2...
Found 30 colleges on page 2
Total scraped so far: 60
...
Scraping page 11...
Found 30 colleges on page 11
Total scraped so far: 330
No more pages available
Scraping completed. Total colleges scraped: 330
✓ Maharashtra: Scraped 330 colleges
✓ Saved to: output\maharashtra_colleges.xlsx

══════════════════════════════════════════════════════════════════
[2/31] Processing: Karnataka
══════════════════════════════════════════════════════════════════
URL: https://collegedunia.com/engineering/karnataka/private-colleges
...

══════════════════════════════════════════════════════════════════
Scraping Complete!
Total colleges: 9,850
═══════════════════════════════════════════════════════════════════
Files created:
═══════════════════════════════════════════════════════════════════
  Maharashtra                330 colleges → output\maharashtra_colleges.xlsx
  Karnataka                  285 colleges → output\karnataka_colleges.xlsx
  Tamil Nadu                 340 colleges → output\tamil-nadu_colleges.xlsx
  Andhra Pradesh             295 colleges → output\andhra-pradesh_colleges.xlsx
  ...
═══════════════════════════════════════════════════════════════════
```

### Log File Example

```log
2026-02-11 17:43:05 - INFO - ======================================================================
2026-02-11 17:43:05 - INFO - College Scraper Application Starting
2026-02-11 17:43:05 - INFO - ======================================================================
2026-02-11 17:43:05 - INFO - Initializing Chrome WebDriver...
2026-02-11 17:43:07 - INFO - WebDriver initialized successfully with webdriver-manager
2026-02-11 17:43:07 - INFO - Navigating to: https://collegedunia.com/engineering/maharashtra/private-colleges
2026-02-11 17:43:09 - INFO - Page loaded successfully: https://collegedunia.com/engineering/maharashtra/private-colleges
2026-02-11 17:43:09 - INFO - Starting scraping process...
2026-02-11 17:43:09 - INFO - Scraping page 1...
2026-02-11 17:43:12 - DEBUG - Found 30 college items on page
2026-02-11 17:43:12 - INFO - Successfully parsed 30 colleges from page
2026-02-11 17:43:12 - INFO - Found 30 colleges on page 1
2026-02-11 17:43:12 - INFO - Total scraped so far: 30
2026-02-11 17:43:15 - INFO - Navigated to page 2
2026-02-11 17:43:15 - INFO - Scraping page 2...
...


## ⚙️ Configuration

### Customization Options

All settings are in [config.py](config.py):

#### 1. States to Scrape

```python
STATES = [
    'andhra-pradesh',
    'maharashtra',
    'karnataka',
    # ... (31 states total)
]
```

**How to customize:**
- Comment out states you don't need
- Reorder to prioritize certain states
- Add new states in lowercase-hyphenated format

#### 2. Data Fields

```python
DATA_FIELDS = [
    'college_name',
    'college_url',
    'address',
    'city',
    'state',
    'scraped_state',
    'ranking'
]
```

**Purpose:** Defines columns in Excel output and order

#### 3. Browser Settings

```python
BROWSER_CONFIG = {
    'headless': True,              # True = no visible browser window
    'window_size': (1920, 1080),   # Browser viewport size
    'user_agent': '...',           # Custom user agent string
    'page_load_timeout': 30,       # Max seconds to wait for page load
    'implicit_wait': 10            # Default wait time for elements
}
```

**Performance tip:** Set `headless=False` to watch scraping in real-time (slower but useful for debugging)

#### 4. Selectors (CollegeDunia Specific)

```python
SELECTORS = {
    'college_item': 'div.jsx-1883085158.collegeCardWrap',
    'college_name': 'h3',
    'location': 'div.text-gray-500',
    'ranking': 'span.text-orange-500',
    'next_button': 'a[rel="next"]'
}
```

**⚠️ Warning:** If CollegeDunia changes their website layout, these selectors will need updating

#### 5. Logging Level

```python
LOG_CONFIG = {
    'log_level': 'INFO',  # Options: DEBUG, INFO, WARNING, ERROR
    'log_dir': 'logs'
}
```

**Debug mode:** Set to 'DEBUG' for verbose output (useful for troubleshooting)

#### 6. Filters (Optional)

```python
FILTERS = {
    'location': None,                # Filter by specific cities/states
    'course': None,                  # Filter by specific courses
    'fees_range': None,              # {'min': 50000, 'max': 200000}
    'min_rating': None               # Minimum rating (0-5)
}
```

**Currently:** All filters are `None` (extracts everything)

## 🔧 Troubleshooting

### Common Issues & Solutions

#### 1. ChromeDriver Not Found

**Error:**
```
WebDriverException: 'chromedriver' executable needs to be in PATH
```

**Solution:**
```bash
# Method 1: Update webdriver-manager
pip install --upgrade webdriver-manager

# Method 2: Clear cache and reinstall
python fix_chromedriver.py
```

**Root Cause:** Chrome browser version doesn't match ChromeDriver version

---

#### 2. No Colleges Found

**Error:** Log shows "No colleges found on page 1"

**Solution:**
```bash
# Run test scraper first
python test_scraper.py

# Check the saved HTML file
# Open: logs/test_page.html in browser
# Inspect the page structure
```

**If page structure changed:**
- Update SELECTORS in [config.py](config.py#L165)
- Compare with live CollegeDunia page (F12 → Elements)

---

#### 3. SSL Certificate Error

**Error:**
```
SSLError: [SSL: CERTIFICATE_VERIFY_FAILED]
```

**Solution:**
```python
# Add to scraper.py chrome_options setup:
chrome_options.add_argument('--ignore-certificate-errors')
chrome_options.add_argument('--ignore-ssl-errors')
```

---

#### 4. Excel File is Empty

**Symptom:** Excel file created but Colleges sheet has no rows

**Debug Steps:**
```bash
# 1. Check log file for errors
Get-Content logs\scraper_*.log | Select-String -Pattern "ERROR"

# 2. Check if parser found colleges
Get-Content logs\scraper_*.log | Select-String -Pattern "Successfully parsed"

# 3. Check if filters removed all data
Get-Content logs\scraper_*.log | Select-String -Pattern "Filtering complete"
```

**Common Cause:** Too-strict filters in config.FILTERS

---

#### 5. Slow Scraping Speed

**Symptoms:** Taking >10 minutes per state

**Optimizations:**
```python
# In config.py BROWSER_CONFIG:
'page_load_timeout': 15,  # Reduce from 30 to 15
'implicit_wait': 5,       # Reduce from 10 to 5

# In scraper.py scroll_to_bottom():
time.sleep(0.3)  # Reduce from 0.5 to 0.3
```

**Trade-off:** Faster scraping but may miss lazy-loaded content

---

#### 6. Memory Error on Large Runs

**Error:**
```
MemoryError: Unable to allocate array
```

**Solution:**
```python
# In config.py:
ADVANCED = {
    'max_colleges': 500  # Limit per state
}

# Or run states individually:
STATES = ['maharashtra']  # Scrape one at a time
```

---

#### 7. Timeout Waiting for Elements

**Error:**
```
TimeoutException: Message: Timeout waiting for element
```

**Solution:**
```python
# In config.py BROWSER_CONFIG:
'page_load_timeout': 60,  # Increase from 30
'implicit_wait': 20        # Increase from 10
```

**When this happens:** Slow internet or server response times

---

### Debug Mode

Enable detailed logging:

```python
# In config.py:
LOG_CONFIG = {
    'log_level': 'DEBUG',  # Changed from INFO
    'console_output': True,
    'log_dir': 'logs'
}
```

**Output:** Every selector, every wait, every parse operation logged

### Verify Installation

```bash
# Check Python version (3.8+ required)
python --version

# Check installed packages
pip list | Select-String "selenium|beautifulsoup4|pandas|openpyxl|webdriver-manager"

# Check Chrome version
Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe" | Select-Object "(default)"
```

## 📁 Project Structure

```
collage_scrap/
│
├── main.py                 # Application entry point & orchestrator
├── scraper.py              # Selenium WebDriver automation
├── parser.py               # BeautifulSoup HTML parsing
├── filters.py              # Data filtering engine
├── exporter.py             # Excel file generation
├── logger.py               # Logging system
├── config.py               # Central configuration
│
├── test_scraper.py         # Single-page test script
├── test_multistate.py      # Multi-state test script (2 states)
├── fix_chromedriver.py     # ChromeDriver cache fix utility
│
├── requirements.txt        # Python dependencies
├── install.bat             # Dependency installation script
├── run.bat                 # Quick launch script
├── README.md               # This file
│
├── output/                 # Excel files (created by scraper)
│   ├── maharashtra_colleges.xlsx
│   ├── karnataka_colleges.xlsx
│   └── ...
│
├── logs/                   # Log files (created by scraper)
│   ├── scraper_20260211_174530.log
│   └── test_page.html
│
└── cache/                  # Progress checkpoints (created by scraper)
    └── scraping_cache.json
```

## 🎯 Use Cases

### 1. Educational Consultant
**Goal:** Build state-wise college databases for client consultations

**Workflow:**
```bash
# Scrape all states
python main.py

# Result: 31 Excel files, one per state
# Use individual state files during consultations
```

### 2. Student Research
**Goal:** Compare colleges in 2-3 specific states

**Workflow:**
```python
# Edit config.py:
STATES = ['maharashtra', 'karnataka', 'tamil-nadu']

# Run scraper
python main.py
```

### 3. Data Analyst
**Goal:** Analyze private engineering college distribution

**Workflow:**
```bash
# 1. Scrape all states
python main.py

# 2. Combine Excel files in pandas:
import pandas as pd
import glob

all_files = glob.glob("output/*_colleges.xlsx")
df_list = [pd.read_excel(f, sheet_name='Colleges') for f in all_files]
combined_df = pd.concat(df_list, ignore_index=True)

# 3. Analyze
print(combined_df.groupby('state').size())
```

### 4. Quick Test Before Production
**Goal:** Verify scraper works before long run

**Workflow:**
```bash
# Test with 2 states first
python test_multistate.py

# Check output files
# If good, run full scrape
python main.py
```

## 📝 Development Notes

### Technology Choices

**Why Selenium?**
- CollegeDunia uses JavaScript to render content
- Simple HTTP requests (requests library) return incomplete HTML
- Selenium renders full page like a real browser

**Why BeautifulSoup?**
- Fast and reliable HTML parsing
- Simple CSS selector syntax
- Handles malformed HTML gracefully

**Why Not Scrapy?**
- Scrapy doesn't natively handle JavaScript rendering
- Would require Scrapy-Selenium integration (more complex)
- Current architecture is simpler for this use case

**Why Pandas?**
- Industry-standard for tabular data
- Built-in Excel export (no manual xlsxwriter code)
- Easy to extend with data analysis

### Performance Metrics

**Typical Performance (per state):**
- Page Load: 2-3 seconds
- Parsing: 0.5-1 second
- Pagination: 1-2 seconds
- Total per page: 4-6 seconds
- Pages per state: 8-15 pages
- **Duration per state: 5-10 minutes**

**Full run (31 states):** 2.5-5 hours

**Optimization potential:**
- Parallel state scraping (would need multi-browser instances)
- Database caching (PostgreSQL/SQLite instead of JSON)
- Headless browser alternatives (Playwright, Puppeteer)

## 🤝 Contributing

### Adding New States

1. Find state URL on CollegeDunia
2. Extract state slug (e.g., `telangana`, `west-bengal`)
3. Add to `config.STATES` list

### Updating Selectors

1. Visit CollegeDunia in browser
2. Open DevTools (F12)
3. Inspect college card element
4. Copy CSS selector
5. Update `config.SELECTORS`

### Adding New Fields

1. Add field to `config.DATA_FIELDS`
2. Update `parser.py` → `_extract_college_data()`
3. Add extraction logic using BeautifulSoup
4. Test with `test_scraper.py`

## 📄 License

This project is for educational purposes. Respect CollegeDunia's robots.txt and Terms of Service.

**Rate Limiting:** Built-in delays to avoid overwhelming servers  
**User-Agent:** Identifies scraper to server administrators  
**Ethical Use:** Do not republish scraped data commercially

## 🔗 Resources

- **CollegeDunia:** https://collegedunia.com/
- **Selenium Docs:** https://selenium-python.readthedocs.io/
- **BeautifulSoup Docs:** https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- **Pandas Docs:** https://pandas.pydata.org/docs/
- **ChromeDriver:** https://chromedriver.chromium.org/

---

**Need Help?** Check logs first: `logs/scraper_*.log`  
**Found a Bug?** Run test_scraper.py and share the log output  
**Feature Request?** Modify config.py and filters.py for custom behavior



**3. Browser Not Opening**
- Check if Chrome is installed
- Try setting `headless: False` in config.py to see what's happening
- Check firewall/antivirus settings

**4. Slow Scraping**
- This is normal! CollegeDunia has 636 colleges
- Each page takes 2-4 seconds (to be respectful)
- Checkpoints save progress every 50 colleges
- Expected time: ~30-60 minutes for all colleges

**5. Website Blocking**
- The scraper is configured with respectful delays
- If blocked, increase delays in `TIMING` settings
- Try running during off-peak hours

## Important Notes

### About CollegeDunia

- **Total Colleges:** ~636 Private Engineering Colleges in Maharashtra
- **Data Quality:** Rankings and addresses come directly from CollegeDunia
- **Updates:** CollegeDunia updates their data regularly
- **Rate Limiting:** The scraper uses 2-4 second delays between requests

### Selectors May Need Updates

If CollegeDunia changes their website layout, you may need to:
1. Run `test_scraper.py` and check `logs/test_page.html`
2. Inspect the HTML structure
3. Update selectors in `config.py`
4. Update extraction logic in `parser.py` if needed

### Expected Runtime

- **Test run:** ~10 seconds (first page only)
- **Full scrape:** ~30-60 minutes (all 636 colleges)
- **With checkpoints:** Can resume if interrupted

## Project Structure

```
collage_scrap/
├── main.py              # Main orchestration script
├── test_scraper.py      # Test script for first page
├── config.py            # Configuration (pre-configured)
├── scraper.py           # Selenium web scraping
├── parser.py            # HTML parsing
├── filters.py           # Filter engine
├── exporter.py          # Excel export
├── logger.py            # Logging system
├── requirements.txt     # Dependencies
├── install.bat          # Installation script
├── run.bat              # Quick run script
├── README.md            # This file
├── logs/                # Execution logs
├── cache/               # Progress checkpoints
└── output/              # Excel files
```

## Configuration Details

### Already Configured

✅ URL: CollegeDunia Maharashtra Private Engineering Colleges  
✅ Data Fields: Name, Address, City, State, Ranking  
✅ Browser: Chrome with appropriate delays  
✅ Selectors: Pre-configured for CollegeDunia structure  

### Can Be Customized

- `BROWSER_CONFIG['headless']` - Set to `True` to run without GUI
- `TIMING` values - Adjust scraping speed
- `CACHE_CONFIG` - Enable/disable checkpoints
- `ADVANCED['max_colleges']` - Limit number of colleges (for testing)

## Support & Legal

### Getting Help

1. Check `logs/` for detailed error messages
2. Run `test_scraper.py` to verify setup
3. Review `logs/test_page.html` to inspect page structure
4. Check configuration in `config.py`

### Legal & Ethical Use

⚠️ **Important:**
- This tool is for educational and personal use only
- Always respect website terms of service
- CollegeDunia data is publicly available but has usage terms
- The scraper uses respectful delays to avoid overloading servers
- Do not use scraped data for commercial purposes without permission
- Review CollegeDunia's robots.txt and terms of service

## Quick Reference

### Common Commands

```bash
# Install dependencies
install.bat

# Test scraping (recommended first)
python test_scraper.py

# Run full scraper
python main.py
# or
run.bat

# With virtual environment
venv\Scripts\activate
python main.py
```

### File Locations

- **Config:** `config.py`
- **Output:** `output/colleges_*.xlsx`
- **Logs:** `logs/scraper_*.log`
- **Test HTML:** `logs/test_page.html`
- **Cache:** `cache/scraping_progress.json`

---

**Current Configuration:**
- Source: https://collegedunia.com/engineering/maharashtra/private-colleges
- Colleges: ~636 Private Engineering Colleges in Maharashtra
- Data: Name, Address, City, State, Ranking
