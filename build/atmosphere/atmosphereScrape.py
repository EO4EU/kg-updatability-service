from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
import datetime
import os
import requests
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

browser.get('https://ads.atmosphere.copernicus.eu/datasets')
time.sleep(10)

denyAll_button = browser.find_element(By.XPATH, '//button[text()="Deny all"]')

denyAll_button.click()
#the hash 8O5MuhDVnp8K7NB0eerXg in the endpoint changes from time to time
datasets_endpoint = "https://ads.atmosphere.copernicus.eu/_next/data/Nqke78wC0cm-fC_1ckcYw/en/"
browser.get(f"{datasets_endpoint}datasets.json")
content = browser.find_element(By.TAG_NAME,"pre").text
parsed_json = json.loads(content)

collections = parsed_json.get('pageProps').get('datasets')

base_path=args.path
save_path = os.path.join(base_path, "atmosphere")
os.makedirs(save_path, exist_ok=True)

for collection in collections:
    id = collection.get('id')
    browser.get(f"https://ads.atmosphere.copernicus.eu/datasets/{id}?tab=overview")
    time.sleep(5)
    script_element = browser.find_element(By.ID, "__NEXT_DATA__")
    json_data = script_element.get_attribute("innerHTML")
    data = json.loads(json_data)
    links = data["props"]["pageProps"]["dataset"]["links"]
    target_href = None
    for link in links:
        href = link.get("href", "")
        if href.startswith(f"https://object-store.os-api.cci2.ecmwf.int:443/cci2-prod-catalogue/resources/{id}/constraints_"):
            target_href = href
            break

    print("Target href:", target_href)

    url = target_href

    headers = {
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36',
        'sec-ch-ua': '"Not(A:Brand";v="99", "Brave";v="133", "Chromium";v="133"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Linux"',
    }

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()  
        path = os.path.join(save_path, f"constraints_{id}.json")
        with open(path, 'w') as json_file:
            json.dump(parsed_json, json_file)
        print("Downloaded JSON successfully!")
    else:
        print(f"Failed to download. Status code: {response.status_code}")

    # call api
    browser.get(f"{datasets_endpoint}datasets/{id}.json?tab=overview&slug={id}")
    content = browser.find_element(By.TAG_NAME,"pre").text
    parsed_json = json.loads(content)
    sections = parsed_json.get('pageProps').get('layout').get('body').get('main').get('sections')
    file_path = os.path.join(save_path, f"{id}.json")
    with open(file_path, 'w') as json_file:
        json.dump(sections, json_file)

    time.sleep(10)


browser.close()
