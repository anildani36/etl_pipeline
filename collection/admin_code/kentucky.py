from datetime import datetime, timezone
import logging
import re
import traceback
from pathlib import Path
from typing import Set

import httpx
from pydantic import HttpUrl
from typing_extensions import override

from collection.http_collector import HttpCollector
from core.registry import register
from decorators.polite_delay import polite_delay
from decorators.rate_limit import rate_limit
from decorators.ttl_cache import ttl_cache
from models import PipelineConfig
from storage import FileStorage

logger = logging.getLogger(__name__)


@register("collector", "kentucky_admin")
class KentuckyCollector(HttpCollector):

    def __init__(self, config: PipelineConfig):
        super().__init__(config)

    @override
    @ttl_cache(600)
    @rate_limit(1)
    @polite_delay(1, 3)
    def _build_url_list(self, base_url: HttpUrl) -> Set[HttpUrl]:
        logger.info(f"{self.__class__.__name__} - Building url list for {base_url}")
        entry_path: str = self.config.collector.scrape_levels[0].entry_path.lstrip("/")
        url_list: Set[HttpUrl] = set()

        for i in range(1, 13000):  # Assuming the extended range as per regulationId in Feb, 2026
            url_list.add(HttpUrl(f"{base_url}/{entry_path}{i}"))

        logger.info(f"{self.__class__.__name__} -  building url list for {base_url}")
        self.file_storage.save_url_list(url_list, Path(f"{self.config.collector.name}_{datetime.now(timezone.utc)}.txt"))
        return url_list

    @override
    @ttl_cache(600)
    @rate_limit(1)
    @polite_delay(1, 3)
    def _download(self, url: HttpUrl):
        """
            Download a file from url and saves to output directory.
            First the document status is checked from response and if
            current, repealed or proposed, then only document is saved.

            Args:
                url (HttpUrl): url to download

            Returns:
                None
        """
        try:
            logger.info(f"{self.__class__.__name__} - Downloading for {url}")
            response: httpx.Response = self._fetch_response(url)
            logger.info(f"Response status {response.status_code} from url: {url}")

            if not response:
                logger.error(f"{self.__class__.__name__} - No response for url: {url}")
                return
            response.raise_for_status()
            data: dict = response.json()

            if data is not None and not self._check_regulation_status(data):
                logger.warning(f"{self.__class__.__name__} - Skipping non-matching status: {url}")
                return

            file_path: Path = self._generate_file_path_from_url(url)
            # Pretty JSON write
            self.file_storage.save_json(data, file_path)
            logger.info(f"{self.__class__.__name__} - File successfully saved: {file_path}")

        except Exception as e:
            logger.exception(f"{self.__class__.__name__} - Download failed for {url}: {e}")
            logger.error(f"{self.__class__.__name__} - Trackback: {traceback.format_exc()}")

    # @override
    # def _generate_file_path_from_url(self, url: HttpUrl) -> Path:
    #     logger.info(f"{self.__class__.__name__} - Generating file path for url: {url}")
    #     regulation_id = url.path.strip("/").split("/")[-1:]
    #     file_name = f"{regulation_id}.{self.config.collector.output.raw_file_ext}"
    #     logger.info(f"{self.__class__.__name__} - File name generated: {file_name}")
    #     return Path(f"{self.output_dir}/{file_name}")

    def _check_regulation_status(self, data: dict) -> bool:
        """
            Extract status.name from response JSON.
            Return True only if status matches allowed pattern.

            Args:
                data (dict): JSON response.

            Returns:
                bool: True if status matches allowed pattern.
        """
        logger.info(f"{self.__class__.__name__} - Checking regulation status for regulation {data.get('regulationId')}")
        status_name = (
            data.get("status", {})
            .get("name", "")
            .strip()
        )
        logger.info(f"{self.__class__.__name__} - Extracted regulation status for regulation: {status_name}")

        # Allow only these statuses
        allowed_pattern = re.compile(
            r"^(Current|Proposed|Repealed)$",
            re.IGNORECASE
        )
        return bool(allowed_pattern.search(status_name))
