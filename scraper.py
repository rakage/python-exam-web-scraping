import argparse
from permit_search import PlanningPermitScraper

def main():
    parser = argparse.ArgumentParser(description="Scrape planning permits")
    parser.add_argument('--start', required=True, help='Start date in format DD/MM/YYYY')
    parser.add_argument('--end', required=True, help='End date in format DD/MM/YYYY')
    args = parser.parse_args()

    scraper = PlanningPermitScraper()

    start_date = args.start
    end_date = args.end
    
    try:
        df = scraper.start_scraping(start_date, end_date)
        scraper.save_data_search(df)

        data_details = scraper.scraping_details(df, max_threads=5)  # Adjust max_threads as needed
        scraper.save_details(data_details)
    finally:
        scraper.driver.quit()

if __name__ == "__main__":
    main()