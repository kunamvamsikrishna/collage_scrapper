"""
Test script to verify scraping works correctly
Run this before running the full scraper
"""
from scraper import CollegeScraper
from parser import CollegeDataParser
from logger import init_logger
import config

def test_scraping():
    """Test scraping on first page only"""
    
    # Initialize logger
    logger = init_logger()
    logger.info("Starting test scrape...")
    
    # Initialize components
    parser = CollegeDataParser()
    
    try:
        # Create scraper
        with CollegeScraper() as scraper:
            logger.info(f"Navigating to: {config.BASE_URL}")
            
            # Navigate to URL
            if not scraper.navigate_to_url(config.BASE_URL):
                logger.error("Failed to load page")
                return
            
            # Scroll to load content
            logger.info("Scrolling to load all content...")
            scraper.scroll_to_bottom()
            
            # Get page source
            html_content = scraper.get_page_source()
            
            if html_content:
                logger.info("Page loaded successfully")
                
                # Save HTML for inspection (optional)
                with open('logs/test_page.html', 'w', encoding='utf-8') as f:
                    f.write(html_content)
                logger.info("Saved page HTML to logs/test_page.html")
                
                # Parse colleges
                colleges = parser.parse_page(html_content)
                
                if colleges:
                    logger.info(f"\nSuccessfully parsed {len(colleges)} colleges!")
                    logger.info("\n" + "="*70)
                    logger.info("FIRST 5 COLLEGES:")
                    logger.info("="*70)
                    
                    for i, college in enumerate(colleges[:5], 1):
                        logger.info(f"\n{i}. {college.get('college_name', 'N/A')}")
                        logger.info(f"   URL: {college.get('college_url', 'N/A')}")
                        logger.info(f"   Address: {college.get('address', 'N/A')}")
                        logger.info(f"   City: {college.get('city', 'N/A')}")
                        logger.info(f"   State: {college.get('state', 'N/A')}")
                        logger.info(f"   Ranking: {college.get('ranking', 'N/A')}")
                    
                    logger.info("\n" + "="*70)
                    logger.info(f"Total colleges found on first page: {len(colleges)}")
                    logger.info("="*70)
                    
                    # Test export
                    logger.info("\nTesting Excel export with sample data...")
                    from exporter import ExcelExporter
                    exporter = ExcelExporter()
                    excel_path = exporter.export_to_excel(
                        colleges[:5],  # Export only first 5 for testing
                        stats={'Test Run': 'First 5 colleges'},
                        filename='test_colleges.xlsx'
                    )
                    
                    if excel_path:
                        logger.info(f"✓ Test Excel file created: {excel_path}")
                    
                    logger.info("\n✓ TEST PASSED!")
                    logger.info("The scraper is working correctly.")
                    logger.info("You can now run: python main.py")
                    
                else:
                    logger.error("No colleges found. Selectors may need adjustment.")
                    logger.error("Check logs/test_page.html to inspect the page structure.")
            else:
                logger.error("Failed to get page content")
                
    except Exception as e:
        logger.error(f"Test failed with error: {str(e)}", exc_info=True)
        logger.error("\nIf you see this error, the selectors may need to be adjusted.")
        logger.error("Check the logs for more details.")

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║           College Scraper - TEST MODE                     ║
    ║           Testing first page only                         ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    test_scraping()
    
    print("\nCheck logs/ directory for detailed output.")
    print("Check output/ directory for test Excel file.")
