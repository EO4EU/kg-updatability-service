from selenium.webdriver.common.by import By
import time
import urllib.parse as urlparse
import urllib.parse as urlparse
from pathlib import Path
import random
import json
import requests





def getMetaData(items,browser,PROJECT_PATH):
    for item in items:
        product_url = item.get('@id')
        item_id = item.get('getId')
        print(f"the item id is:{item_id}")
        print(product_url)
        parsed_url = urlparse.urlparse(product_url)
        path = parsed_url.path.lstrip('/')
        # time.sleep(random.randint(3,6))
        # print(f"https://land.copernicus.eu/en/products/{path}")
        # browser.get(f"https://land.copernicus.eu/en/products/{path}")

        destination_dir = f"{PROJECT_PATH}/{item_id}"
        directory = Path(destination_dir)
        directory.mkdir(parents=True, exist_ok=True)
        print(f"https://land.copernicus.eu/++api++/@search?b_size=99999&metadata_fields:list=blocks&metadata_fields:list=blocks_layout&path=/{path}&portal_type=DataSetAccordion&review_state=published&sort_on=getObjPositionInParent")
        browser.get(f"https://land.copernicus.eu/++api++/@search?b_size=99999&metadata_fields:list=blocks&metadata_fields:list=blocks_layout&path=/{path}&portal_type=DataSetAccordion&review_state=published&sort_on=getObjPositionInParent")
        try:
            content = browser.find_element(By.TAG_NAME,"pre").text
        except :
            continue
        parsed_json = json.loads(content)
        with open(f"{destination_dir}/{item_id}.json", 'w') as json_file:
            json.dump(parsed_json, json_file)

        time.sleep(2)
        try:
            browser.get(product_url)
        except:
            try:
                browser.refresh() 
            except:
                continue
        try:
            XML_button = browser.find_element(By.XPATH, '//a[text()="XML"]')
            xml_link = XML_button.get_attribute('href')
            xml_netloc = urlparse.urlparse(xml_link).netloc
        except :
            continue


        time.sleep(random.randint(2,3))
        if xml_netloc == "sdi.eea.europa.eu":
            browser.get(xml_link)
            try:
                xml_section = browser.find_element(By.CLASS_NAME,"pretty-print")
            except :
                continue
            if xml_section:
                with open(f"{destination_dir}/{item_id}.xml", 'w', encoding='utf-8') as file:
                    file.write(xml_section.text)
                    print(f"XML saved to {item_id}.xml")
            else:
                print("No XML section found.")
        elif xml_netloc == "globalland.vito.be":

            # url = f"https://globalland.vito.be/geonetwork/srv/api/records/{item_id}/formatters/xml?attachment=true"
            url = xml_link

            headers = {
                "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
                "accept-language": "en-US,en;q=0.8"
            }

            response = requests.get(url, headers=headers)

            with open(f"{destination_dir}/{item_id}.xml", 'w', encoding='utf-8') as file:
                file.write(response.text)


        time.sleep(random.randint(5,10))