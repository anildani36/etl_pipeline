import logging
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Set, List
from urllib.parse import unquote

import httpx
from pydantic import HttpUrl

from core.interfaces.base_collector import BaseCollector
from decorators.polite_delay import polite_delay
from decorators.rate_limit import rate_limit
from decorators.ttl_cache import ttl_cache
from models.pipeline_config import PipelineConfig, ScrapeLevelConfig, CollectorFileNamingConfig
from parsers.html_parser import HtmlBs4Parser
from storage import FileStorage

logger = logging.getLogger(__name__)


class HttpCollector(BaseCollector):
    def __init__(self, config: PipelineConfig):
        self.config = config

        # Output Directory
        self.output_dir: Path = Path(config.collector.output.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.client: httpx.Client = httpx.Client(
            headers=self.config.collector.network.headers,
            timeout=30,
            verify=True
        )
        self.html_parser = HtmlBs4Parser()
        self.file_storage = FileStorage(self.output_dir)

    def collect(self):
        """
            Collect the data from state site using http collector

            This is the entry point for collector. Function runs build url to capture
            all hyperlinks scraping over levels and then save to files using download
            function.

            Returns:
                None
        """
        logger.info(
            f"{self.__class__.__name__} - Starting http collector for {self.config.project.name} version {self.config.project.version}")
        base_url: HttpUrl = HttpUrl(self.config.collector.network.base_url.strip('/'))
        final_urls: Set[HttpUrl] = self._build_url_list(base_url)

        if final_urls:
            logger.info(f"{self.__class__.__name__} - Collected {len(final_urls)} urls")
            logger.info(f"{self.__class__.__name__} - Starting to download files from collected urls")
            for url in final_urls:
                self._download(url)
            logger.info(f"{self.__class__.__name__} - File download from collected urls completed successfully")
        logger.info(
            f"{self.__class__.__name__} - Http collector for {self.config.project.name} version {self.config.project.version} completed successfully")

    def _build_url_list(self, base_url: HttpUrl) -> Optional[Set[HttpUrl]]:
        """
            Build url list to download the docs from the site.
            The function will extract the links until the scrape levels described in config using
            level_pattern attribute. If the save_raw attribute is set to True, the function will
            return set of links else continue for next level iteration.

            Args:
                 base_url (HttpUrl): base url of state site

            Returns:
                Set[HttpUrl]: url list

        """
        logger.info(f"{self.__class__.__name__} - Building url list for {base_url}")
        scrape_levels: List[ScrapeLevelConfig] = self.config.collector.scrape_levels
        logger.info(f"{self.__class__.__name__} - Levels to scrape: {len(scrape_levels)}")
        url: HttpUrl = HttpUrl(f"{base_url}{scrape_levels[0].entry_path}")
        current_urls: Set[HttpUrl] = {url}

        for level in scrape_levels:
            logger.info(f"{self.__class__.__name__} - Scraping level: {level.name}")
            next_level_urls: Set[HttpUrl] = set()

            for url in current_urls:
                response: httpx.Response = self._fetch_response(url)
                if response is None:
                    logger.error(f"{self.__class__.__name__} - No response or request timed out for url: {url}")
                    continue

                logger.info(f"{self.__class__.__name__} - Extracting required hyperlinks from response")
                extracted = self.html_parser.extract_links_with_pattern(
                    base_url=url,
                    html=response.text,
                    pattern=level.link_pattern,
                )
                logger.info(f"{self.__class__.__name__} - Hyperlinks extracting from response completed")

                next_level_urls.update(extracted)

            logger.info(f"{self.__class__.__name__} - Collected {len(next_level_urls)} URLs at level {level.name}")

            # If this level is final raw level → return links
            if level.save_raw:
                self.file_storage.save_url_list(next_level_urls, Path(f"{self.config.collector.name}_{datetime.now(timezone.utc)}.txt"))
                return next_level_urls

            # Otherwise continue to next level
            current_urls = next_level_urls
        logger.info(f"{self.__class__.__name__} - Finished building url list for {base_url}")
        return None

    @ttl_cache(600)
    @rate_limit(1)
    @polite_delay(1, 3)
    def _download(self, url: HttpUrl):
        """
            Download a file from url and saves to output directory

            Args:
                 url (HttpUrl): url to download

            Returns:
                None
        """
        try:
            logger.info(f"{self.__class__.__name__} - Downloading for {url}")
            response: httpx.Response = self._fetch_response(url)
            if not response:
                logger.error(f"{self.__class__.__name__} - No response for url: {url}")
                return

            file_path: Path = self._generate_file_path_from_url(url)
            file_path.write_bytes(response.content)
            logger.info(f"{self.__class__.__name__} - Downloaded {url} response to {file_path}")

        except Exception as e:
            logger.exception(f"{self.__class__.__name__} - Download failed for {url}: {e}")
            logger.error(f"{self.__class__.__name__} - Trackback: {traceback.format_exc()}")

    @ttl_cache(600)
    @rate_limit(1)
    @polite_delay(1, 3)
    def _fetch_response(self, url: HttpUrl) -> Optional[httpx.Response]:
        """
            Fetch url response using httpx.

            Args:
                 url (HttpUrl): url to fetch.

            Returns:
                Optional[httpx.Response]: response from httpx.

            Exceptions:
                httpx.RequestError
                httpx.HTTPError
        """
        try:
            logger.info(f"{self.__class__.__name__} - Fetching response for url: {url}")
            response: httpx.Response = self.client.get(str(url), timeout=30)
            response.raise_for_status()
            logger.info(f"{self.__class__.__name__} - Response status {response.status_code} from url: {url}")
            return response
        except httpx.RequestError as e:
            logger.exception(f"{self.__class__.__name__} - Request error for {url}: {e}")
        except httpx.HTTPStatusError as e:
            logger.exception(f"{self.__class__.__name__} - HTTP error for {url}: {e}")
        return None

    def _generate_file_path_from_url(self, url: HttpUrl) -> Path:
        """
            Generate a filesystem-safe file path from the given URL.

            Transforms the URL into a valid filename by replacing forward slashes ('/')
            with underscores ('_') and returns the corresponding Path where the
            downloaded content should be stored.

            Args:
                url (HttpUrl): The source URL of the file to be downloaded.

            Returns:
                Path: Absolute or relative filesystem path where the URL content
                should be saved.
        """
        logger.info(f"{self.__class__.__name__} - Generating file path for url: {url}")
        file_name_config: CollectorFileNamingConfig = self.config.collector.output.file_naming
        logger.info(f"{self.__class__.__name__} - Collector filename config: {file_name_config}")
        file_name = self._generate_file_name(url, file_name_config)
        # file_name = unquote("_".join(url.path.strip("/").split("/")))
        logger.info(f"{self.__class__.__name__} - File name generated: {file_name}")
        return Path(f"{self.output_dir}/{file_name}.{self.config.collector.output.raw_file_ext}")


    def _generate_file_name(self, url: HttpUrl, config: CollectorFileNamingConfig) -> str:
        path_parts = url.path.strip("/").split("/")

        start = config.path_index_start
        end = config.path_index_end
        sep = config.separator

        name = sep.join(path_parts[start:end])

        if config.decode_url:
            name = unquote(name)

        return name