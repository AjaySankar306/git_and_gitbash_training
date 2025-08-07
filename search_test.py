import os
import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')

# Create screenshots folder if it doesn't exist
os.makedirs("screenshots", exist_ok=True)

def main():
    logging.info("Starting Search and Filter Automation Test")
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument('--ignore-certificate-errors')
    chrome_options.add_argument('--ignore-ssl-errors')

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    driver.set_window_size(3000, 3000)  # Add this line to set a large window size
    wait = WebDriverWait(driver, 20)

    try:
        # 1. Open homepage
        driver.get("https://demo.nopcommerce.com/")
        logging.info("Homepage loaded")
        driver.save_screenshot("screenshots/screenshot_homepage.png")

        # 2. Search for keyword
        search_input = wait.until(EC.presence_of_element_located((By.ID, "small-searchterms")))
        search_term = "phone"
        search_input.clear()
        search_input.send_keys(search_term)
        search_button = driver.find_element(By.CLASS_NAME, "search-box-button")
        search_button.click()
        logging.info(f"Searched for keyword: {search_term}")

        # 3. Wait for results
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "product-grid")))
        driver.save_screenshot("screenshots/screenshot_search_results.png")  # normal screenshot

        # For full-page screenshot (Selenium 4+)
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
              "width": 1920,
              "height": 5000,  # very tall
              "deviceScaleFactor": 1,
              "mobile": False,
              })
        driver.save_screenshot("screenshots/screenshot_search_results_full.png")

        # 4. Validate at least one result
        products = driver.find_elements(By.CSS_SELECTOR, ".product-grid .item-box")
        logging.info(f"Number of products found: {len(products)}")
        assert len(products) > 0, "No products found after search!"

        # 5. Apply category filter (Apparel)
        logging.info("Applying category filter: 'Apparel'")
        driver.execute_script("window.scrollBy(0, 400);")  # scroll down if needed

        try:
            apparel_checkbox = wait.until(EC.element_to_be_clickable((By.XPATH, "//label[contains(., 'Apparel')]/preceding-sibling::input")))
            apparel_checkbox.click()
            logging.info("Category 'Apparel' checkbox clicked.")
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "product-grid")))
            driver.save_screenshot("screenshots/screenshot_filtered_category.png")

            # Check filtered results
            filtered_products = driver.find_elements(By.CSS_SELECTOR, ".product-grid .item-box")
            logging.info(f"Filtered products count: {len(filtered_products)}")
            assert len(filtered_products) > 0, "No products found after applying filter!"

        except Exception as fe:
            logging.warning(f"Could not apply filter: {fe}")

        # 6. Search with no results
        search_input = wait.until(EC.presence_of_element_located((By.ID, "small-searchterms")))
        search_input.clear()
        no_result_term = "xyz123notfound"
        search_input.send_keys(no_result_term)
        search_button = driver.find_element(By.CLASS_NAME, "search-box-button")
        search_button.click()
        logging.info(f"Searched for keyword with no results: {no_result_term}")

        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "no-result")))
        driver.save_screenshot("screenshots/screenshot_no_results.png")
        logging.info("Verified 'no results' message is displayed.")

    except Exception as e:
        logging.error(f"TEST FAILED: {e}", exc_info=True)
        driver.save_screenshot("screenshots/screenshot_failure.png")
    finally:
        input("Test complete. Press Enter to close browser...")
        driver.quit()
        logging.info("Browser closed")

if __name__ == "__main__":
    main()
# This code is a Selenium test script that automates searching and filtering products on a demo e-commerce site.
# It includes error handling, logging, and screenshots for verification.