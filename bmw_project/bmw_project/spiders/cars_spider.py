import json
import os
import re
import scrapy
from dotenv import load_dotenv
load_dotenv()

from ..items import BmwProjectItem

MAX_PAGES = int(os.getenv("MAX_PAGES"))

class CarsSpiderSpider(scrapy.Spider):
    name = "cars_spider"
    allowed_domains = ["usedcars.bmw.co.uk"]
    base_url = "https://usedcars.bmw.co.uk/vehicle/api/list/?payment_type=cash&size=23&source=home&page={}"

    headers = {
        'accept': 'application/json, text/plain, */*',
        'accept-language': 'en-US,en;q=0.9',
        'referer': 'https://usedcars.bmw.co.uk/result/?payment_type=cash&size=23&source=home',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }

    async def start(self):
        init_url = 'https://usedcars.bmw.co.uk/result/?payment_type=cash&size=23&source=home'
        yield scrapy.Request(url=init_url, headers=self.headers, callback=self.get_token_and_start_api)

    def get_token_and_start_api(self, response):
        csrf_token = None
        for cookie_bytes in response.headers.getlist('Set-Cookie'):
            cookie_str = cookie_bytes.decode('utf-8')
            if 'csrftoken=' in cookie_str:
                csrf_token = cookie_str.split('csrftoken=')[1].split(';')[0]
                break

        if not csrf_token:
            self.logger.error("Unable to retrieve CSRF token.")
            return

        self.logger.info(f"CSRF token retrieved successfully.")

        self.headers['x-csrftoken'] = csrf_token

        for page in range(1, MAX_PAGES+1):
            url = self.base_url.format(page)
            yield scrapy.Request(
                url=url,
                headers=self.headers,
                callback=self.parse,
                dont_filter=True
            )

    def parse(self, response):
        try:
            data = response.json()
        except ValueError:
            self.logger.error(f"Parsing error on: {response.url}")
            return

        results = data.get('results', [])

        for car in results:
            advert_id = car.get('advert_id')
            if advert_id:
                detail_url = f"https://usedcars.bmw.co.uk/vehicle/{advert_id}"

                yield scrapy.Request(
                    url=detail_url,
                    callback=self.parse_detail,
                    headers=self.headers,
                    cb_kwargs={'advert_id': advert_id}
                )

        self.logger.info(f"Found {len(results)} items on: {response.url}")

    def parse_detail(self, response, advert_id):
        item = BmwProjectItem()

        script_text = response.xpath("//script[contains(text(), 'UVL.AD =')]/text()").get()

        if script_text:
            match = re.search(r'UVL\.AD\s*=\s*(\{.*?\});\s*UVL\.', script_text, re.DOTALL)

            if match:
                json_string = match.group(1)

                try:
                    ad_data = json.loads(json_string)

                    item['model'] = ad_data.get('title')
                    item['name'] = ad_data.get('sale_title')
                    item['mileage'] = str(ad_data.get('condition_and_state', {}).get('mileage', ''))
                    item['registered'] = ad_data.get('dates', {}).get('registration')

                    engine_data = ad_data.get('engine', {})
                    engine_size = engine_data.get('size', {})
                    engine_cc = engine_size.get('cc', None)
                    if engine_cc:
                        item['engine'] = f"{engine_cc} cc"
                    else:
                        item['engine'] = None

                    range_val = ad_data.get('battery', {}).get('range', {}).get('value')
                    item['range'] = f"{range_val} miles" if range_val else None

                    colour_info = ad_data.get('colour', {})
                    item['exterior'] = colour_info.get('manufacturer_colour') or colour_info.get('colour')

                    item['fuel'] = ad_data.get('specification', {}).get('raw_fuel_type') or ad_data.get('engine',
                                                                                                        {}).get('fuel')
                    item['transmission'] = ad_data.get('specification', {}).get('transmission')

                    item['registration'] = ad_data.get('identification', {}).get('registration')
                    item['upholstery'] = ad_data.get('specification', {}).get('interior')

                except json.JSONDecodeError as e:
                    self.logger.error(f"Error decoding jsong on advert_id {advert_id}: {e}")
            else:
                self.logger.warning(f"Failed to find JSON on: {advert_id}")
        else:
            self.logger.warning(f"Failed to find UVL.AD script on: {advert_id}")

        yield item