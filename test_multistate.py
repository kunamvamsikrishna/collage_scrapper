"""
Quick test script to verify multi-state scraping works
Tests with just 2-3 states before running full scrape
"""
import config
from main import CollegeScraperApp
from exporter import ExcelExporter

def test_multistate():
    """Test scraping a few states"""
    print("\n" + "="*70)
    print("  Testing Multi-State Scraping")
    print("  Testing with 2 states: Maharashtra and Karnataka")
    print("  Each state will be saved to a separate Excel file")
    print("="*70 + "\n")
    
    # Test with just 2 states
    test_states = ['maharashtra', 'karnataka']
    total_colleges = 0
    state_summary = []
    
    for idx, state in enumerate(test_states, 1):
        state_name = state.replace('-', ' ').title()
        print(f"\n[{idx}/{len(test_states)}] Processing: {state_name}")
        print("-"*70)
        
        try:
            # Update BASE_URL for current state
            config.BASE_URL = config.BASE_URL_TEMPLATE.format(state=state)
            print(f"URL: {config.BASE_URL}")
            
            # Create app instance
            app = CollegeScraperApp()
            app.run()
            
            # Save state-specific file
            if app.all_colleges:
                # Add state info
                for college in app.all_colleges:
                    college['scraped_state'] = state_name
                
                # Export to state-specific file
                exporter = ExcelExporter()
                state_filename = f'test_{state}_colleges.xlsx'
                output_file = exporter.export_to_excel(app.all_colleges, filename=state_filename)
                
                total_colleges += len(app.all_colleges)
                state_summary.append({
                    'state': state_name,
                    'colleges': len(app.all_colleges),
                    'file': output_file
                })
                print(f"✓ {state_name}: Found {len(app.all_colleges)} colleges")
                print(f"✓ Saved to: {output_file}")
            else:
                print(f"⚠ {state_name}: No colleges found")
        
        except Exception as e:
            print(f"✗ Error: {str(e)}")
            continue
    
    # Display summary
    if state_summary:
        print(f"\n{'='*70}")
        print(f"Test Complete!")
        print(f"Total colleges: {total_colleges}")
        print(f"\n{'='*70}")
        print("Files created:")
        print(f"{'='*70}")
        for summary in state_summary:
            print(f"  {summary['state']:<20} {summary['colleges']:>5} colleges → {summary['file']}")
        print(f"{'='*70}")
        print("\nIf this looks good, run 'python main.py' to scrape all 31 states!")
    else:
        print("\n✗ No colleges were scraped. Check logs for errors.")

if __name__ == "__main__":
    test_multistate()
