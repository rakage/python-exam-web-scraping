from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from datetime import datetime
import time
import json
import os
from permit_details_thread import PermitDetailThread

class PlanningPermitScraper:
    def __init__(self):
        chrome_options = Options()
        # chrome_options.add_argument('--headless')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.wait = WebDriverWait(self.driver, 10)
        self.all_permits = []
        self.date_collected = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def scroll_to_element(self, element):
        """Scroll element into view using JavaScript"""
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        time.sleep(1)

    def click_with_retry(self, element):
        """Attempt to click an element with retry logic"""
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                self.scroll_to_element(element)
                element = self.wait.until(EC.element_to_be_clickable(element))
                element.click()
                return True
            except ElementClickInterceptedException:
                if attempt == max_attempts - 1:
                    self.driver.execute_script("arguments[0].click();", element)
                time.sleep(1)
            except Exception as e:
                print(f"Click attempt {attempt + 1} failed: {str(e)}")
                if attempt == max_attempts - 1:
                    raise

    def extract_table_data(self):
        """Extract data from the current page's table"""
        table = self.driver.find_element(By.CLASS_NAME, "table")
        rows = table.find_elements(By.TAG_NAME, "tr")[1:]  # Skip header row
        
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 5:
                app_link = cells[0].find_element(By.TAG_NAME, "a")
                url = app_link.get_attribute("href")
                
                permit_data = {
                    'id': cells[0].text,
                    'url': url,
                    'date_collected': self.date_collected,
                    'received_date': cells[1].text,
                    'address': cells[2].text,
                    'proposal': cells[3].text,
                    'status': cells[4].text
                }
                self.all_permits.append(permit_data)

    def save_data_search(self, df):
        """Save the data in multiple formats"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        export_dir = 'permit_exports'
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)
        
        base_filename = f'planning_permits_{timestamp}'
        
        # Save as CSV
        csv_path = os.path.join(export_dir, f'{base_filename}.csv')
        df.to_csv(csv_path, index=False)
        print(f"Data saved as CSV: {csv_path}")
        
        # Save as XLSX
        xlsx_path = os.path.join(export_dir, f'{base_filename}.xlsx')
        df.to_excel(xlsx_path, index=False)
        print(f"Data saved as Excel: {xlsx_path}")
        
        # Save as JSON
        json_path = os.path.join(export_dir, f'{base_filename}.json')
        df.to_json(json_path, orient='records', indent=2)
        print(f"Data saved as JSON: {json_path}")

    def start_scraping(self, start_date, end_date):
        """Main method to start the scraping process"""
        try:
            self.driver.get("https://www.melbourne.vic.gov.au/planning-permit-register")
            
            date_range_tab = self.wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "a[href='#edit-date-range-pane']")
            ))
            self.click_with_retry(date_range_tab)
            
            start_date_input = self.wait.until(EC.presence_of_element_located(
                (By.ID, "edit-date-range-pane-application-decision-date-from")
            ))
            self.scroll_to_element(start_date_input)
            start_date_input.send_keys(start_date)
            
            end_date_input = self.driver.find_element(By.ID, "edit-date-range-pane-application-decision-date-to")
            self.scroll_to_element(end_date_input)
            end_date_input.send_keys(end_date)
            
            search_button = self.driver.find_element(By.ID, "edit-date-range-pane-submit")
            self.click_with_retry(search_button)
            
            while True:
                table = self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "table")))
                self.scroll_to_element(table)
                time.sleep(2)
                
                self.extract_table_data()
                
                try:
                    next_button = self.driver.find_element(By.XPATH, "//a[contains(text(),'[Next >>]')]")
                    if not next_button.is_displayed():
                        break
                    self.click_with_retry(next_button)
                    time.sleep(2)
                except NoSuchElementException:
                    break
                
        except Exception as e:
            print(f"An error occurred: {str(e)}")
            
        return pd.DataFrame(self.all_permits)

    def scraping_details(self, df, max_threads=5):
        """Threaded scraping of permit details"""
        all_threads = []
        results = []
        active_threads = []
        
        for _, row in df.iterrows():
            # Create and start new thread
            thread = PermitDetailThread(row)
            all_threads.append(thread)
            
            # Manage active threads
            while len(active_threads) >= max_threads:
                # Remove finished threads
                active_threads = [t for t in active_threads if t.is_alive()]
                time.sleep(0.1)
            
            thread.start()
            active_threads.append(thread)
            print(f"Started thread for {row['url']}")

        # Wait for all threads to complete
        for thread in all_threads:
            thread.join()
            if thread.result is not None:
                results.append(thread.result)
        
        return results
    
    def save_details(self, data):
        """Save the permit details in multiple formats"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        export_dir = 'permit_details'
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)
        
        base_filename = f'permit_details_{timestamp}'
        
        # Save as JSON
        json_path = os.path.join(export_dir, f'{base_filename}.json')
        with open(json_path, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Details saved as JSON: {json_path}")

        # Save as CSV
        df = pd.DataFrame(data)
        csv_path = os.path.join(export_dir, f'{base_filename}.csv')
        df.to_csv(csv_path, index=False)
        print(f"Details saved as CSV: {csv_path}")

        # Save as XLSX
        xlsx_path = os.path.join(export_dir, f'{base_filename}.xlsx')
        df.to_excel(xlsx_path, index=False)
        print(f"Details saved as Excel: {xlsx_path}")

    def __del__(self):
        """Cleanup method"""
        try:
            self.driver.quit()
        except:
            pass
