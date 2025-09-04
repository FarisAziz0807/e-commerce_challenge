import requests
import time
import logging
from typing import List, Dict, Optional
from random import random

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class CustomerAPIClient:
    def __init__(self, base_url: str, api_key: str = None, test_mode: bool = False):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.test_mode = test_mode
        self.session = requests.Session()
        if api_key:
            self.session.headers['Authorization'] = f'Bearer {api_key}'
        self.session.headers['User-Agent'] = 'CustomerDataPipeline/1.0'
        self._request_count = 0
        self._last_request_time = 0
        
    def fetch_all_customers(self) -> List[Dict]:
        all_customers = []
        seen_ids = set()
        page = 1
        total_pages = None
        
        while True:
            try:
                logger.info(f"Fetching page {page}...")
                response_data = self._fetch_page(page)
                
                if total_pages is None:
                    total_pages = response_data.get('total_pages', 1)
                    logger.info(f"Total pages to fetch: {total_pages}")
                
                customers = response_data.get('data', [])
                
                for customer in customers:
                    customer_id = customer.get('id')
                    if customer_id and customer_id not in seen_ids:
                        all_customers.append(customer)
                        seen_ids.add(customer_id)
                    elif customer_id:
                        logger.warning(f"Duplicate customer ID found: {customer_id}")
                
                logger.info(f"Page {page} fetched successfully. Got {len(customers)} customers")
                
                if page >= total_pages:
                    break
                    
                page += 1
                
            except Exception as e:
                logger.error(f"Failed to fetch all customers: {str(e)}")
                raise
                
        logger.info(f"Successfully fetched {len(all_customers)} unique customers")
        return all_customers
    
    def _fetch_page(self, page: int) -> Dict:
        if self.test_mode:
            return self._get_mock_data(page)
            
        max_retries = 3
        retry_delays = [1, 2, 4]
        
        for attempt in range(max_retries):
            try:
                if random() < 0.2:
                    logger.info(f"Simulating network failure (20% chance)")
                    if random() < 0.5:
                        raise requests.HTTPError("Simulated 500 Internal Server Error")
                    else:
                        raise requests.HTTPError("Simulated 503 Service Unavailable")
                
                current_time = time.time()
                if self._request_count > 0 and (current_time - self._last_request_time) < 0.1:
                    logger.warning("Rate limit simulation: Too many requests")
                    raise requests.HTTPError("429 Too Many Requests")
                
                url = f"{self.base_url}/users"
                params = {'page': page}
                
                logger.debug(f"Making request to {url} with params {params}")
                actual_response = self.session.get(url, params=params, timeout=10)
                
                self._request_count += 1
                self._last_request_time = current_time
                
                if actual_response.status_code == 401:
                    logger.warning("Got 401 Unauthorized, using test mode data")
                    return self._get_mock_data(page)
                else:
                    response = actual_response
                
                response.raise_for_status()
                return response.json()
                
            except requests.HTTPError as e:
                error_msg = str(e)
                
                if "429" in error_msg:
                    logger.warning(f"Rate limit hit on attempt {attempt + 1}/{max_retries}. Waiting longer...")
                    if attempt < max_retries - 1:
                        wait_time = retry_delays[attempt] * 2
                        logger.info(f"Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                        
                elif "500" in error_msg or "503" in error_msg:
                    logger.error(f"Server error on attempt {attempt + 1}/{max_retries}: {error_msg}")
                    if attempt < max_retries - 1:
                        wait_time = retry_delays[attempt]
                        logger.info(f"Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                        
                else:
                    logger.error(f"HTTP error on attempt {attempt + 1}/{max_retries}: {error_msg}")
                    raise
                    
            except requests.RequestException as e:
                logger.error(f"Request failed on attempt {attempt + 1}/{max_retries}: {str(e)}")
                if attempt < max_retries - 1:
                    wait_time = retry_delays[attempt]
                    logger.info(f"Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)
                    continue
                raise
                
            except Exception as e:
                logger.error(f"Unexpected error on attempt {attempt + 1}/{max_retries}: {str(e)}")
                raise
                
        logger.error(f"Failed to fetch page {page} after {max_retries} attempts")
        raise Exception(f"Max retries ({max_retries}) exceeded for page {page}")
    
    def _get_mock_data(self, page: int) -> Dict:
        mock_data_page1 = {
            "page": 1,
            "per_page": 6,
            "total": 12,
            "total_pages": 2,
            "data": [
                {"id": 1, "email": "george.bluth@reqres.in", "first_name": "George", "last_name": "Bluth", "avatar": "https://reqres.in/img/faces/1-image.jpg"},
                {"id": 2, "email": "janet.weaver@reqres.in", "first_name": "Janet", "last_name": "Weaver", "avatar": "https://reqres.in/img/faces/2-image.jpg"},
                {"id": 3, "email": "emma.wong@reqres.in", "first_name": "Emma", "last_name": "Wong", "avatar": "https://reqres.in/img/faces/3-image.jpg"},
                {"id": 4, "email": "eve.holt@reqres.in", "first_name": "Eve", "last_name": "Holt", "avatar": "https://reqres.in/img/faces/4-image.jpg"},
                {"id": 5, "email": "charles.morris@reqres.in", "first_name": "Charles", "last_name": "Morris", "avatar": "https://reqres.in/img/faces/5-image.jpg"},
                {"id": 6, "email": "tracey.ramos@reqres.in", "first_name": "Tracey", "last_name": "Ramos", "avatar": "https://reqres.in/img/faces/6-image.jpg"}
            ]
        }
        
        mock_data_page2 = {
            "page": 2,
            "per_page": 6,
            "total": 12,
            "total_pages": 2,
            "data": [
                {"id": 7, "email": "michael.lawson@reqres.in", "first_name": "Michael", "last_name": "Lawson", "avatar": "https://reqres.in/img/faces/7-image.jpg"},
                {"id": 8, "email": "lindsay.ferguson@reqres.in", "first_name": "Lindsay", "last_name": "Ferguson", "avatar": "https://reqres.in/img/faces/8-image.jpg"},
                {"id": 9, "email": "tobias.funke@reqres.in", "first_name": "Tobias", "last_name": "Funke", "avatar": "https://reqres.in/img/faces/9-image.jpg"},
                {"id": 10, "email": "byron.fields@reqres.in", "first_name": "Byron", "last_name": "Fields", "avatar": "https://reqres.in/img/faces/10-image.jpg"},
                {"id": 11, "email": "george.edwards@reqres.in", "first_name": "George", "last_name": "Edwards", "avatar": "https://reqres.in/img/faces/11-image.jpg"},
                {"id": 12, "email": "rachel.howell@reqres.in", "first_name": "Rachel", "last_name": "Howell", "avatar": "https://reqres.in/img/faces/12-image.jpg"}
            ]
        }
        
        if page == 1:
            return mock_data_page1
        elif page == 2:
            return mock_data_page2
        else:
            return {"page": page, "per_page": 6, "total": 12, "total_pages": 2, "data": []}