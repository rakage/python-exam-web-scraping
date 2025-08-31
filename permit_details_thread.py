from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from webdriver_manager.chrome import ChromeDriverManager
import threading
import time
from datetime import datetime

class PermitDetailThread(threading.Thread):
    def __init__(self, row_data):
        threading.Thread.__init__(self)
        self.row_data = row_data
        self.result = None

    def run(self):
        """Scrape details for a single permit"""
        chrome_options = Options()
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        wait = WebDriverWait(driver, 10)
        
        data = {}
        try:
            # Navigate to the permit URL
            driver.get(self.row_data['url'])
            time.sleep(2)
            table = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "pscf-vertical-table"))
            )

            data['id'] = None
            data['details_url'] = self.row_data['url']
            data['date_scraped'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Extract data from the table
            rows = table.find_elements(By.TAG_NAME, "tr")
            
            for row in rows:
                try:
                    header = row.find_element(By.TAG_NAME, "th").text.strip()
                    value = row.find_element(By.TAG_NAME, "td").text.strip()

                    # Extract application number as ID
                    if header == "Application number":
                        data['id'] = value

                    # Store all other fields
                    if header:  # Only store if header is not empty
                        data[header] = value

                except Exception as e:
                    print(f"Error processing row: {e}")
                    continue
            
        except Exception as e:
            print(f"An error occurred for {self.row_data['url']}: {str(e)}")
        finally:
            driver.quit()
            self.result = data
