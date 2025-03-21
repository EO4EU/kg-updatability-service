from selenium import webdriver 
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
import urllib.parse as urlparse
from findXML import getMetaData 
import os
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--path", required=True, help="Base directory for saving data")

args = parser.parse_args()



base_path=args.path
save_path = os.path.join(base_path, "land")
os.makedirs(save_path, exist_ok=True)

CHROMEDRIVER_PATH = ChromeDriverManager().install()
PROJECT_PATH = save_path 
chrome_options = Options()
chrome_options.add_experimental_option("prefs", {
  "download.default_directory": PROJECT_PATH,
  "download.prompt_for_download": False,
  "download.directory_upgrade": True,
  "safebrowsing.enabled": True
})
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-gpu') 
chrome_options.add_argument("--incognito")
browser = webdriver.Chrome(
    service=Service(CHROMEDRIVER_PATH),
    options=chrome_options
)

browser.get("https://land.copernicus.eu/en/dataset-catalog")
time.sleep(4)

browser.get("https://land.copernicus.eu/++api++/en/dataset-catalog/@querystring-search?query=%7B%22metadata_fields%22%3A%22_all%22%2C%22b_size%22%3A%2210%22%2C%22query%22%3A%5B%7B%22i%22%3A%22portal_type%22%2C%22o%22%3A%22plone.app.querystring.operation.selection.any%22%2C%22v%22%3A%5B%22DataSet%22%5D%7D%5D%2C%22b_start%22%3A0%7D")

content = browser.find_element(By.TAG_NAME,"pre").text
parsed_json = json.loads(content)
last_page = parsed_json.get('batching').get('last')
last_page_parsed_url = urlparse.urlparse(last_page)
query_params = urlparse.parse_qs(last_page_parsed_url.query)
last_page_value = query_params.get('b_start', [None])[0]
items = parsed_json.get('items')
getMetaData(items,browser,PROJECT_PATH)

for i in range(10,int(last_page_value)+1,10):
    browser.get(f"https://land.copernicus.eu/++api++/en/dataset-catalog/@querystring-search?query=%7B%22metadata_fields%22%3A%22_all%22%2C%22b_size%22%3A%2210%22%2C%22query%22%3A%5B%7B%22i%22%3A%22portal_type%22%2C%22o%22%3A%22plone.app.querystring.operation.selection.any%22%2C%22v%22%3A%5B%22DataSet%22%5D%7D%5D%2C%22b_start%22%3A{i}%7D")
    content = browser.find_element(By.TAG_NAME,"pre").text
    parsed_json = json.loads(content)
    items = parsed_json.get('items')
    getMetaData(items,browser,PROJECT_PATH)


browser.close()