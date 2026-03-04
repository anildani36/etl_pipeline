import hashlib
import logging
import re
import time
from pathlib import Path

import httpx
from pydantic import HttpUrl

from collection.http_collector import HttpCollector
from core.registry import register
from storage import FileStorage

logger = logging.getLogger(__name__)

@register("collector", "kentucky_admin")
class KentuckyCollector(HttpCollector):

    def __init__(self):
        super().__init__(self.config)
        self.output_dir: Path = Path(self.config.transformer.output.output_dir)
        self.file_storage = FileStorage(self.output_dir)


    def collect(self):
        """
            Collect the data from state site using http collector

            Returns:
                None
        """
        logger.info(f"Starting {self.__class__.__name__}")
        base_url: str = self.config.collector.network.base_url.rstrip("/")
        entry_path: str = self.config.collector.scrape_levels[0].entry_path.lstrip("/")

        batch_size: int = 20
        counter: int = 0

        for i in range(1, 13000):  # Assuming the extended range as per regulationId in Feb, 2026
            full_url = HttpUrl(f"{base_url}/{entry_path}{i}")

            try:
                self.download(full_url)
            except Exception as e:
                logger.exception(f"Failed download for ID {i}: {e}")

            counter += 1
            # polite scraping
            if counter % batch_size == 0:
                logging.info("Sleeping for 1 second (polite scraping)...")
                time.sleep(1)

        logger.info(f"Finished {self.__class__.__name__}")

    def download(self, url: HttpUrl):
        """
            Download a file from url and saves to output directory

            Args:
                url: url to download

            Returns:
                None
        """
        logger.info(f"Downloading for {url}")
        response: httpx.Response = self.client.get(url)
        logger.info(f"Response status {response.status_code} from url: {url}")
        response.raise_for_status()
        data: dict = response.json()

        if not self.check_regulation_status(data):
            logger.warning(f"Skipping non-matching status: {url}")
            return

        regulation_id = data.get("regulationId")
        if regulation_id:
            filename = f"{regulation_id}.{self.config.collector.output.raw_file_ext}"
        else:
            # fallback to hash
            file_hash = hashlib.sha256(response.content).hexdigest()
            filename = f"{file_hash}.{self.config.collector.output.raw_file_ext}"

        file_path: Path = Path(f"{self.output_dir}/{filename}")

        # Pretty JSON write
        self.file_storage.save_json(data, file_path)
        logger.info(f"File saved: {file_path}")


    def build_url_list(self, url: HttpUrl) -> list[HttpUrl]:
        pass

    def check_regulation_status(self, data: dict) -> bool:
        """
            Extract status.name from response JSON.
            Return True only if status matches allowed pattern.

            Args:
                data (dict): JSON response.

            Returns:
                bool: True if status matches allowed pattern.
        """

        status_name = (
            data.get("status", {})
            .get("name", "")
            .strip()
        )

        # Allow only these statuses
        allowed_pattern = re.compile(
            r"^(Current|Proposed|Repealed)$",
            re.IGNORECASE
        )

        return bool(allowed_pattern.search(status_name))
