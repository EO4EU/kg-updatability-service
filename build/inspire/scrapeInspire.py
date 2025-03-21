from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
import time
import os
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--path", required=True, help="Base directory for saving data")

args = parser.parse_args()



# JavaScript code to set up a mutation observer on a table with a specific class
mutation_script = """
let targetTable = document.querySelector(".ecl-table__body"); 
if (targetTable) {
    let observer = new MutationObserver(mutations => {
        document.body.setAttribute('data-table-changed', 'true');
    });
    observer.observe(targetTable, { childList: true, subtree: true, characterData: true });
}
"""


CHROMEDRIVER_PATH = ChromeDriverManager().install()
chrome_options = Options()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-gpu') 
chrome_options.add_argument("--incognito")
browser = webdriver.Chrome(
    service=Service(CHROMEDRIVER_PATH),
    options=chrome_options
)

browser.get('https://inspire-geoportal.ec.europa.eu/srv/eng/catalog.search#/results?country=el&view=priorityOverview&theme=none&iacs=none&legislation=none&envdomain=none&basedomain=0')
time.sleep(60)

accept_cookies_button = browser.find_element(By.XPATH, '//a[text()="Accept all cookies"]')
accept_cookies_button.click()

metadata_links = browser.find_elements(By.XPATH,'//a[@aria-label="Metadata"]')
links = []
for m_link in metadata_links:
    link = m_link.get_attribute('href')
    links.append(link)


# Inject the observer script into the page
browser.execute_script(mutation_script)
next_page_button = browser.find_element(By.XPATH, '//a[@aria-label="Go to next page"]')
time.sleep(5)
next_page_button.click()
time.sleep(10)


newContent = False
while True:
    # Wait until a change in the table is detected
    try: 
        newContent = WebDriverWait(browser, 60).until(lambda driver: driver.execute_script("return document.body.getAttribute('data-table-changed')") == 'true')
    except TimeoutException:
        break
        

    if newContent:
        print("Table content has changed!")
        browser.execute_script("document.body.setAttribute('data-table-changed', 'false');")

        time.sleep(10)
        metadata_links = browser.find_elements(By.XPATH,'//a[@aria-label="Metadata"]')
        for m_link in metadata_links:
            # a_element = row.find_element(By.XPATH,'//a[@href]')
            link = m_link.get_attribute('href')
            links.append(link)



        time.sleep(5)
        next_page_button.click()
    else:
        break


count = 1
base_path=args.path
save_path = os.path.join(base_path, "inspire")
os.makedirs(save_path, exist_ok=True)
browser.quit()
newBrowser = webdriver.Chrome(
    service=Service(CHROMEDRIVER_PATH),
    options=chrome_options
)
accept_cookies_button = newBrowser.find_element(By.XPATH, '//a[text()="Accept all cookies"]')
accept_cookies_button.click()


for product_link in links:
    try:
        newBrowser.get(product_link)
        time.sleep(5)
        metadata = newBrowser.find_element(By.ID,'dataset_metadata-content')
        html_content = metadata.get_attribute("outerHTML")
    except Exception as e:
        print("An error occurred:", e)
        exit()

    # Write the HTML content to a file
    file_path = os.path.join(save_path,f"metatada_{count}.html")
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(html_content)

    count+=1

newBrowser.close()