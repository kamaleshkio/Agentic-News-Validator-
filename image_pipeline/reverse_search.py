import os
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoogleLensSearch:
    def __init__(self, headless=True):
        self.options = Options()
        if headless:
            self.options.add_argument("--headless")
        self.options.add_argument("--disable-gpu")
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--window-size=1920,1080")
        # Add user agent to avoid bot detection
        self.options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    def reverse_search(self, image_path: str):
        """
        Automates Google Lens search by uploading an image.
        Returns: { "titles": [], "links": [], "snippets": [], "status": "success | failed" }
        """
        driver = None
        try:
            abs_image_path = os.path.abspath(image_path)
            if not os.path.exists(abs_image_path):
                return {"status": "failed", "error": "Image file not found"}

            logger.info("Initializing Edge driver for Google Lens...")
            service = Service(EdgeChromiumDriverManager().install())
            driver = webdriver.Edge(service=service, options=self.options)

            # 1. Open Google Images
            driver.get("https://www.google.com/imghp")
            time.sleep(2)

            # 2. Click "Search by image" icon (some regions might have different selectors)
            # Standard selector for the Lens/Camera icon
            try:
                camera_icon = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "div.nS41id, .GUn96b"))
                )
                camera_icon.click()
            except Exception as e:
                logger.warning(f"Could not find camera icon via CSS, trying fallback: {e}")
                # Fallback: find by aria-label or title
                camera_icon = driver.find_element(By.XPATH, "//div[@aria-label='Search by image' or @title='Search by image']")
                camera_icon.click()

            # 3. Upload file
            # Google Lens shows an input[type="file"] or a drop area
            file_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file'], input[name='encoded_image']"))
            )
            file_input.send_keys(abs_image_path)
            
            logger.info("Image uploaded, waiting for Lens results...")

            # 4. Wait for Lens results container
            # Lens results usually appear in a side panel or new page
            # We look for result items. Class names for lens results are often 'VBa79c' or similar
            # A more robust way is to wait for the URL to change to google.com/search?hl=...
            WebDriverWait(driver, 20).until(lambda d: "lens" in d.current_url or "search" in d.current_url)
            time.sleep(3) # Extra time for JS to render results

            # 5. Extract results
            # Note: Google Lens UI changes frequently. These selectors might need updates.
            # Usually search results have <a> tags with titles.
            results = {
                "titles": [],
                "links": [],
                "snippets": [],
                "status": "success"
            }

            # Try to find common result elements
            # Lens 'Visual matches' or 'Search' results
            titles_el = driver.find_elements(By.CSS_SELECTOR, "div.UAi9V, .G19mrd, .Wyo04c") 
            for el in titles_el[:10]: # Top 10
                text = el.text.strip()
                if text:
                    results["titles"].append(text)

            links_el = driver.find_elements(By.CSS_SELECTOR, "a.LAA3Bc, .GUn96b a")
            for el in links_el[:10]:
                href = el.get_attribute("href")
                if href and href not in results["links"]:
                    results["links"].append(href)

            # If the above fails, try a broader search for any links with text in the results area
            if not results["titles"]:
                logger.warning("Primary selectors failed, trying generic scrape.")
                # Look for all result cards
                cards = driver.find_elements(By.XPATH, "//div[@role='listitem' or @data-item-id]")
                for card in cards[:10]:
                    try:
                        title_el = card.find_element(By.TAG_NAME, "h3")
                        link_el = card.find_element(By.TAG_NAME, "a")
                        results["titles"].append(title_el.text)
                        results["links"].append(link_el.get_attribute("href"))
                    except:
                        continue

            logger.info(f"Extracted {len(results['titles'])} results from Google Lens.")
            return results

        except Exception as e:
            logger.error(f"Google Lens Search failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
        finally:
            if driver:
                driver.quit()

if __name__ == "__main__":
    # Test stub
    searcher = GoogleLensSearch(headless=False) # Visual debug
    test_img = "test.jpg"
    if os.path.exists(test_img):
        res = searcher.reverse_search(test_img)
        print(res)
