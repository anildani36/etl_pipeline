import logging
import traceback
from pathlib import Path
from typing import Optional, List, Set
from urllib.parse import unquote

import httpx
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from pydantic import HttpUrl

from core.interfaces.base_collector import BaseCollector
from decorators.polite_delay import polite_delay
from decorators.rate_limit import rate_limit
from decorators.ttl_cache import ttl_cache
from models.pipeline_config import PipelineConfig, ScrapeLevelConfig, CollectorFileNamingConfig
from parsers.html_parser import HtmlBs4Parser

logger = logging.getLogger(__name__)


class JsRenderedCollector(BaseCollector):
    def __init__(self, config: PipelineConfig):
        self.config: PipelineConfig = config
        self.output_dir: Path = Path(config.collector.output.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.client = httpx.Client(
            headers=self.config.collector.network.headers,
            timeout=30,
            verify=True
        )
        self.html_parser = HtmlBs4Parser()

    def collect(self):
        """
            Collect the data from state site using http collector

            Returns:
                None
        """
        logger.info(
            f"{self.__class__.__name__} - Starting JS rendered collector for {self.config.project.name} version {self.config.project.version}")
        base_url: HttpUrl = HttpUrl(self.config.collector.network.base_url.strip('/'))
        final_urls: Set[HttpUrl] = self._build_url_list(base_url)

        if final_urls:
            logger.info(f"{self.__class__.__name__} - Collected {len(final_urls)} urls")
            logger.info(f"{self.__class__.__name__} - Starting to download files from collected urls")
            for url in final_urls:
                self._download(url)
            logger.info(f"{self.__class__.__name__} - File download from collected urls completed successfully")

        logger.info(
            f"{self.__class__.__name__} - JS rendered collector for {self.config.project.name} version {self.config.project.version} completed successfully")

    def _build_url_list(self, base_url: HttpUrl) -> Set[HttpUrl]:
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
                response = self._fetch_response(url)
                if response is None:
                    logger.error(f"{self.__class__.__name__} - No response or request timed out for url: {url}")
                    continue

                logger.info(f"{self.__class__.__name__} - Extracting required hyperlinks from response")
                extracted = self.html_parser.extract_links_with_pattern(
                    base_url=url,
                    html=response,
                    pattern=level.link_pattern,
                )
                logger.info(f"{self.__class__.__name__} - Hyperlinks extracting from response completed")

                next_level_urls.update(extracted)

            logger.info(f"{self.__class__.__name__} - Collected {len(next_level_urls)} URLs at level {level.name}")

            # If this level is final raw level → return links
            if level.save_raw:
                return next_level_urls

            # Otherwise continue to next level
            current_urls = next_level_urls
        logger.info(f"{self.__class__.__name__} - Finished building url list for {base_url}")
        return current_urls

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
            response = httpx.get(str(url))

            if not response:
                logger.error(f"{self.__class__.__name__} - No response for url: {url}")
                return

            response.raise_for_status()
            logger.info(f"{self.__class__.__name__} - Response status {response.status_code} for url: {url}")

            file_path: Path = self._generate_file_path_from_url(url)
            file_path.write_text(response.text)
            logger.info(f"{self.__class__.__name__} - Downloaded {url} response to {file_path}")

        except Exception as e:
            logger.exception(f"{self.__class__.__name__} - Download failed for {url}: {e}")
            logger.error(f"{self.__class__.__name__} - Trackback: {traceback.format_exc()}")

    @ttl_cache(600)
    @rate_limit(1)
    @polite_delay(1, 3)
    def _fetch_response(self, url: HttpUrl) -> Optional[str]:
        """
            Fetch URL response for JavaScript-rendered pages via Playwright

            Args:
                url (HttpUrl): Target URL.

            Returns:
                Optional[str]:
                    HTML content as string if successful.
                    None if request fails.

            Raises:
                PlaywrightTimeoutError
                Exception: Any other exception raised.
        """
        try:
            logger.info(f"{self.__class__.__name__} - Rendering via Playwright: {url}")

            with sync_playwright() as p:
                logger.info(f"{self.__class__.__name__} - Initializing chromium instance")
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()

                logger.info(f"{self.__class__.__name__} - Rendering page for url: {url} in chromium instance")
                response = page.goto(str(url), wait_until="networkidle")

                # Check HTTP status from Playwright response
                if response is None:
                    logger.error(f"{self.__class__.__name__} - No response object returned for {url}")
                    browser.close()
                    return None

                status_code: int = response.status
                logger.info(f"{self.__class__.__name__} - Response status {status_code} for {url}")
                if status_code != 200:
                    logger.warning(f"{self.__class__.__name__} - Non-200 status code: {status_code} for {url}")
                    return None

                html: str = page.content()
                logger.info(f"{self.__class__.__name__} - HTML retrieved from {url} response")
                return html

        except PlaywrightTimeoutError as e:
            logger.exception(f"{self.__class__.__name__} - Timeout rendering {url}: {e}")
            logger.exception(f"{self.__class__.__name__} - Trackback: {traceback.format_exc()}")

        except Exception as e:
            logger.exception(f"{self.__class__.__name__} - Unexpected error rendering {url}: {e}")
            logger.exception(f"{self.__class__.__name__} - Trackback: {traceback.format_exc()}")

        finally:
            logger.info(f"{self.__class__.__name__} - Closing chromium instance {url}")
            browser.close()
        logger.info(f"{self.__class__.__name__} - Playwright rendering completed successfully for {url}")

        return None

    def _generate_file_path_from_url(self, url: HttpUrl) -> Path:
        """
            Generate file name and file path from url replacing '/' to '_'

            Args:
                url (HttpUrl): url of file to download

            Returns:
                Path: file path to save url response or data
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