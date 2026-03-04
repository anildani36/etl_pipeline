from abc import abstractmethod
from pathlib import Path
from typing import Optional

import httpx
from pydantic import HttpUrl

from core.interfaces.base_collector import BaseCollector
from models.pipeline_config import PipelineConfig
import logging

logger = logging.getLogger(__name__)

class HttpCollector(BaseCollector):
    def __init__(self, config: PipelineConfig):
        self.config: PipelineConfig = config
        self.output_dir: Path = Path(config.collector.output.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.client = httpx.Client(
            headers=self.config.collector.network.headers,
            timeout=30,
            verify=False # Check for verify certificate logic
        )

    def collect(self):
        pass

    @abstractmethod
    def download(self, url: HttpUrl):
        pass

    @abstractmethod
    def build_url_list(self, url: HttpUrl) -> list[HttpUrl]:
        pass

    def fetch_response(self, url: HttpUrl) -> Optional[httpx.Response]:
        """
            Fetch url response using httpx.

            Args:
                 url (str): url to fetch.

            Returns:
                Optional[httpx.Response]: response from httpx.

            Exceptions:
                httpx.RequestError:
                httpx.HTTPError:
        """
        try:
            logger.info(f"Fetching response for url: {url}")
            response: httpx.Response = self.client.get(str(url))
            response.raise_for_status()
            logger.info(f"Response status {response.status_code} from url: {url}")
            return response
        except httpx.RequestError as e:
            logger.exception(f"Request error for {url}: {e}")
        except httpx.HTTPStatusError as e:
            logger.exception(f"HTTP error for {url}: {e}")
        return None
