import re
import json
import logging
from typing import List, Dict, Any, Optional
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class SpotahomeClient:
    """
    HTTP Client to interact with Spotahome and extract search results.
    """
    
    BASE_URL = "https://www.spotahome.com"
    DEFAULT_USER_AGENT = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    def __init__(self, proxies: Optional[Dict[str, str]] = None, timeout: int = 15):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": self.DEFAULT_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        })
        self.proxies = proxies
        self.timeout = timeout

    def fetch_search_page(self, city_path: str = "milan--italy") -> str:
        """
        Fetches the HTML source of the Spotahome search results page for a given city.
        
        Args:
            city_path: The URL path for the city (e.g., 'milan--italy', 'rome--italy').
            
        Returns:
            The raw HTML content of the page.
        """
        url = f"{self.BASE_URL}/s/{city_path}"
        logger.info(f"Fetching listings page: {url}")
        
        try:
            response = self.session.get(url, proxies=self.proxies, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching search page: {e}")
            raise

    def extract_stream_blocks(self, html: str) -> List[List[Any]]:
        """
        Extracts and parses all JS enqueued stream data blocks from the HTML.
        
        These blocks contain React Router serialized data payloads.
        
        Returns:
            A list of decoded stream JSON arrays.
        """
        # Find all occurrences of streamController.enqueue("...")
        pattern = r'streamController\.enqueue\("(.*?)"\)'
        matches = re.findall(pattern, html, re.DOTALL)
        
        decoded_blocks = []
        for idx, raw_str in enumerate(matches):
            # The enqueued string is a JavaScript string literal.
            # We can decode Javascript escapes by parsing it as a JSON string literal.
            # Convert newlines to escaped sequences first to prevent JSON parse errors.
            js_string = raw_str.replace('\n', '\\n')
            try:
                decoded_str = json.loads(f'"{js_string}"')
                try:
                    data = json.loads(decoded_str)
                    if isinstance(data, list):
                        decoded_blocks.append(data)
                        logger.debug(f"Successfully parsed stream block #{idx} of size {len(data)}")
                    else:
                        logger.warning(f"Decoded stream block #{idx} was not a list, got {type(data)}")
                except json.JSONDecodeError:
                    logger.debug(f"Stream block #{idx} payload is not direct JSON.")
            except Exception as e:
                logger.error(f"Failed to decode JS string escape in stream block #{idx}: {e}")
                
        return decoded_blocks
