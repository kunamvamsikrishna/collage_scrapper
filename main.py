"""
Main orchestration script for college scraper
Entry point for running the scraping application
"""
import os
import sys
import json
import signal
from datetime import datetime
from logger import init_logger, get_logger
from scraper import CollegeScraper
from parser import CollegeDataParser
from filters import FilterEngine
from exporter import ExcelExporter
import config


class CollegeScraperApp:
    """Main application class that orchestrates the scraping workflow"""
    
    def __init__(self):
        """Initialize the application"""
        # Initialize logger
        self.logger = init_logger(config.LOG_CONFIG['log_dir'])
        self.logger.info("="*70)
        self.logger.info("College Scraper Application Starting")
        self.logger.info("="*70)
        
        # Initialize components
        self.scraper = None
        self.parser = CollegeDataParser()
        self.filter_engine = FilterEngine()
        self.exporter = ExcelExporter()
        
        # State tracking
        self.all_colleges = []
        self.scraped_count = 0
        self.error_count = 0
        self.start_time = None
        
        # Cache file path
        self.cache_file = config.CACHE_CONFIG['cache_file']
        
        # Setup signal handler for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle interrupt signals (Ctrl+C) gracefully"""
        self.logger.warning("\nInterrupt received! Saving progress...")
        self._save_checkpoint()
        if self.scraper:
            self.scraper.close()
        sys.exit(0)
    
    def run(self):
        """Main execution method"""
        try:
            self.start_time = datetime.now()
            
            # Display configuration
            self._display_configuration()
            
            # Check for cached progress
            resume_possible = self._check_cache()
            
            if resume_possible:
                response = input("Resume from previous session? (y/n): ").lower()
                if response == 'y':
                    self._load_checkpoint()
            
            # Clear cache if configured
            if config.CACHE_CONFIG['clear_cache_on_start'] and not resume_possible:
                self._clear_cache()
            
            # Initialize scraper
            self.logger.info("Initializing web scraper...")
            self.scraper = CollegeScraper()
            
            # Navigate to base URL
            if not self.scraper.navigate_to_url(config.BASE_URL):
                self.logger.error("Failed to load base URL. Aborting.")
                return
            
            # Apply filters on website if applicable
            if any(v is not None and v != [] for v in config.FILTERS.values()):
                self.scraper.apply_website_filters(config.FILTERS)
            
            # Scrape colleges
            self._scrape_all_pages()
            
            # Apply post-scraping filters
            self.logger.info("Applying filters to scraped data...")
            filtered_colleges = self.filter_engine.apply_filters(self.all_colleges)
            
            # Note: Export is now handled by the main() function with state-specific filenames
            # For multi-state scraping, each state is saved separately with its state name
            
            # Display final summary
            self._display_summary(filtered_colleges)
            
            # Clear cache after successful completion
            self._clear_cache()
            
        except Exception as e:
            self.logger.error(f"Unexpected error in main execution: {str(e)}", exc_info=True)
            self._save_checkpoint()
            
        finally:
            # Cleanup
            if self.scraper:
                self.scraper.close()
            
            elapsed_time = datetime.now() - self.start_time if self.start_time else None
            if elapsed_time:
                self.logger.info(f"Total execution time: {elapsed_time}")
            
            self.logger.info("="*70)
            self.logger.info("College Scraper Application Finished")
            self.logger.info("="*70)
    
    def _scrape_all_pages(self):
        """Scrape colleges from all pages"""
        self.logger.info("Starting scraping process...")
        
        page_num = 1
        no_more_pages = False
        
        while not no_more_pages:
            self.logger.info(f"Scraping page {page_num}...")
            
            # Scroll to load all content (if lazy loading)
            self.scraper.scroll_to_bottom()
            
            # Get page HTML
            html_content = self.scraper.get_page_source()
            
            if not html_content:
                self.logger.warning(f"Failed to get HTML content for page {page_num}")
                break
            
            # Parse colleges from page
            colleges = self.parser.parse_page(html_content)
            
            if not colleges:
                self.logger.warning(f"No colleges found on page {page_num}")
                # Try pagination anyway
            else:
                # Add to collection
                self.all_colleges.extend(colleges)
                self.scraped_count += len(colleges)
                
                self.logger.info(f"Found {len(colleges)} colleges on page {page_num}")
                self.logger.info(f"Total scraped so far: {self.scraped_count}")
                
                # Save checkpoint periodically
                if self.scraped_count % config.CACHE_CONFIG['checkpoint_interval'] == 0:
                    self._save_checkpoint()
            
            # Check max colleges limit
            if config.ADVANCED.get('max_colleges'):
                if self.scraped_count >= config.ADVANCED['max_colleges']:
                    self.logger.info(f"Reached max colleges limit: {config.ADVANCED['max_colleges']}")
                    break
            
            # Try to go to next page
            if not self.scraper.handle_pagination():
                self.logger.info("No more pages available")
                no_more_pages = True
            else:
                page_num += 1
        
        self.logger.info(f"Scraping completed. Total colleges scraped: {self.scraped_count}")
    
    def _save_checkpoint(self):
        """Save current progress to cache"""
        if not config.CACHE_CONFIG['enabled']:
            return
        
        try:
            checkpoint_data = {
                'timestamp': datetime.now().isoformat(),
                'scraped_count': self.scraped_count,
                'colleges': self.all_colleges,
                'error_count': self.error_count
            }
            
            os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
            
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(checkpoint_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Progress saved to cache: {len(self.all_colleges)} colleges")
            
        except Exception as e:
            self.logger.error(f"Failed to save checkpoint: {str(e)}")
    
    def _load_checkpoint(self):
        """Load progress from cache"""
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                checkpoint_data = json.load(f)
            
            self.all_colleges = checkpoint_data.get('colleges', [])
            self.scraped_count = checkpoint_data.get('scraped_count', 0)
            self.error_count = checkpoint_data.get('error_count', 0)
            
            self.logger.info(f"Resumed from checkpoint: {len(self.all_colleges)} colleges loaded")
            
        except Exception as e:
            self.logger.error(f"Failed to load checkpoint: {str(e)}")
    
    def _check_cache(self):
        """Check if cache exists and is valid"""
        if not config.CACHE_CONFIG['enabled']:
            return False
        
        return os.path.exists(self.cache_file)
    
    def _clear_cache(self):
        """Clear cache file"""
        try:
            if os.path.exists(self.cache_file):
                os.remove(self.cache_file)
                self.logger.debug("Cache cleared")
        except Exception as e:
            self.logger.warning(f"Failed to clear cache: {str(e)}")
    
    def _display_configuration(self):
        """Display current configuration"""
        self.logger.info("Configuration:")
        self.logger.info(f"  Base URL: {config.BASE_URL}")
        
        # Display active filters
        active_filters = self.filter_engine.get_filter_summary()
        if active_filters:
            self.logger.info("  Active Filters:")
            for key, value in active_filters.items():
                self.logger.info(f"    - {key}: {value}")
        else:
            self.logger.info("  Filters: None (scraping all colleges)")
        
        self.logger.info(f"  Headless Mode: {config.BROWSER_CONFIG['headless']}")
        self.logger.info(f"  Cache Enabled: {config.CACHE_CONFIG['enabled']}")
        self.logger.info("")
    
    def _calculate_statistics(self, colleges):
        """Calculate scraping statistics"""
        stats = {
            'Total Scraped': self.scraped_count,
            'After Filtering': len(colleges),
            'Filtered Out': self.scraped_count - len(colleges),
            'Errors Encountered': self.error_count,
            'Scraping Duration': str(datetime.now() - self.start_time) if self.start_time else 'N/A'
        }
        
        # Add data statistics
        data_stats = self.exporter.get_data_statistics(colleges)
        stats.update(data_stats)
        
        return stats
    
    def _display_summary(self, colleges):
        """Display final summary"""
        self.logger.info("\n" + "="*70)
        self.logger.info("SCRAPING SUMMARY")
        self.logger.info("="*70)
        
        stats = self._calculate_statistics(colleges)
        
        for key, value in stats.items():
            self.logger.info(f"{key:.<40} {value}")
        
        self.logger.info("="*70 + "\n")


def main():
    """Entry point - scrapes all states"""
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║           College Details Web Scraper - ALL STATES            ║
    ║           Version 2.0                                         ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    
    print(f"Scraping {len(config.STATES)} Indian states for private engineering colleges...\n")
    print("Each state will be saved to a separate Excel file.\n")
    
    total_colleges = 0
    total_states = len(config.STATES)
    successful_states = 0
    state_summary = []
    
    for idx, state in enumerate(config.STATES, 1):
        state_name = state.replace('-', ' ').title()
        print(f"\n{'='*70}")
        print(f"[{idx}/{total_states}] Processing: {state_name}")
        print(f"{'='*70}")
        
        try:
            # Update BASE_URL for current state
            config.BASE_URL = config.BASE_URL_TEMPLATE.format(state=state)
            
            # Create app instance for this state
            app = CollegeScraperApp()
            app.run()
            
            # Save colleges from this state to separate file
            if app.all_colleges:
                # Add state info to each college
                for college in app.all_colleges:
                    college['scraped_state'] = state_name
                
                # Save to state-specific Excel file
                from exporter import ExcelExporter
                exporter = ExcelExporter()
                state_filename = f'{state}_colleges.xlsx'
                output_file = exporter.export_to_excel(app.all_colleges, filename=state_filename)
                
                total_colleges += len(app.all_colleges)
                successful_states += 1
                state_summary.append({
                    'state': state_name,
                    'colleges': len(app.all_colleges),
                    'file': output_file  
                })
                print(f"✓ {state_name}: Scraped {len(app.all_colleges)} colleges")
                print(f"✓ Saved to: {output_file}")
            else:
                print(f"⚠ {state_name}: No colleges found")
        
        except KeyboardInterrupt:
            print(f"\n\n⚠ Scraping interrupted by user at {state_name}")
            print(f"Scraped {total_colleges} colleges from {successful_states}/{idx} states.")
            print("\nFiles have been saved for each state processed.")
            break
        
        except Exception as e:
            print(f"✗ Error scraping {state_name}: {str(e)}")
            print("Continuing with next state...\n")
            continue
    
    # Display final summary
    if successful_states > 0:
        print(f"\n\n{'='*70}")
        print(f"SCRAPING COMPLETE!")
        print(f"{'='*70}")
        print(f"✓ Total colleges scraped: {total_colleges}")
        print(f"✓ States successfully processed: {successful_states}/{total_states}")
        print(f"\n{'='*70}")
        print("State-wise Summary:")
        print(f"{'='*70}")
        for summary in state_summary:
            print(f"  {summary['state']:<25} {summary['colleges']:>5} colleges → {summary['file']}")
        print(f"{'='*70}")
    else:
        print("\n✗ No colleges were scraped from any state.")
    
    print("\nApplication finished. Check the 'output' folder for results.")
    print("Check the 'logs' folder for detailed execution logs.")


if __name__ == "__main__":
    main()
