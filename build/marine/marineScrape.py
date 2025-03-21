from selenium import webdriver 
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import time
from random import randint
import os
import datetime
import requests
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--path", required=True, help="Base directory for saving data")

args = parser.parse_args()



def extract_keys(d):
    keys = []
    for k, v in d.items():
        full_key = f"{k}" 
        keys.append(full_key)
    return keys



base_path=args.path
save_path = os.path.join(base_path, "marine")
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


browser.get("https://data.marine.copernicus.eu/products?q=*")

time.sleep(randint(3,6))

url = "https://data-be-prd.marine.copernicus.eu/api/datasets"

headers = {
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.7",
    "Connection": "keep-alive",
    "Origin": "https://data.marine.copernicus.eu",
    "Referer": "https://data.marine.copernicus.eu/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
    "Sec-GPC": "1",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36",
    "content-type": "application/json",
    "sec-ch-ua": '"Not(A:Brand";v="99", "Brave";v="133", "Chromium";v="133"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Linux"',
}

data = {
    "app": "cmems",
    "facets": [
        "favorites",
        "timeRange",
        "vertLevels",
        "elevationRange",
        "colors",
        "mainVariables",
        "areas",
        "indicatorFamilies",
        "featureTypes",
        "tempResolutions",
        "sources",
        "processingLevel",
        "directives",
        "communities",
        "originatingCenter",
        "external",
    ],
    "facetValues": {},
    "freeText": "*",
    "dateRange": {"begin": None, "end": None, "coverFull": False},
    "elevationRange": {"begin": None, "end": None},
    "offset": 0,
    "size": 1000,
    "variant": "summary",
    "lang": "en",
    "includeOmis": True,
    "includeExternal": True,
    "__myOcean__": True,
}

response = requests.post(url, headers=headers, json=data)
if response.status_code == 200:
    jsonResponse = response.json()

    # Extract keys from the 'datasets' key
    all_keys = extract_keys(jsonResponse['datasets'])

    unique_keys = list(set(all_keys))
    unique_keys.sort()
    for key in unique_keys:
        time.sleep(randint(5,9))
        browser.get(f"https://data-be-prd.marine.copernicus.eu/api/metadata/{key}")
        try:
            xml_section = browser.find_element(By.CLASS_NAME,"pretty-print")
        except :
            continue
        if xml_section:
            file_path = os.path.join(save_path, f"{key}.xml")
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(xml_section.text)
                print(f"XML saved to {key}.xml")
        else:
            print("No XML section found.")



browser.close()