from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
import os
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--path", required=True, help="Base directory for saving data")

args = parser.parse_args()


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

browser.get('https://cds.climate.copernicus.eu/datasets')
time.sleep(10)

denyAll_button = browser.find_element(By.XPATH, '//button[text()="Deny all"]')

denyAll_button.click()

browser.get('https://cds.climate.copernicus.eu/api/catalogue/v1/datasets?limit=30&page=0&sortby=update')


content = browser.find_element(By.TAG_NAME,"pre").text
parsed_json = json.loads(content)

collections = parsed_json.get('collections')

base_path=args.path
save_path = os.path.join(base_path, "climate")

os.makedirs(save_path, exist_ok=True)

for collection in collections:
    id = collection.get('id')
    links = collection.get('links')
    for link in links:
        if link.get('rel') == 'self':
            gotoLink = link.get('href')
            break
    browser.get(f"https://cds.climate.copernicus.eu/datasets/{id}?tab=overview")
    time.sleep(5)
    # call api
    #the hash 8O5MuhDVnp8K7NB0eerXg in the endpoint changes from time to time
    browser.get(f"https://cds.climate.copernicus.eu/_next/data/Nqke78wC0cm-fC_1ckcYw/en/datasets/{id}.json?tab=overview&slug={id}")
    content = browser.find_element(By.TAG_NAME,"pre").text
    parsed_json = json.loads(content)
    sections = parsed_json.get('pageProps').get('layout').get('body').get('main').get('sections')
    file_path = os.path.join(save_path, f"{id}.json")
    with open(file_path, 'w') as json_file:
        json.dump(sections, json_file)

    time.sleep(10)



browser.close()