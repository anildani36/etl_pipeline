import hashlib
import logging
from pathlib import Path
from typing import Set, List

from pydantic import HttpUrl

from collection.http_collector import HttpCollector
from core.registry import register
from models import ScrapeLevelConfig
from parsers.html_parser import HtmlBs4Parser

logger = logging.getLogger(__name__)

@register("collector", "virginia_admin")
class VirginiaCollector(HttpCollector):

    def __init__(self, config):
        super().__init__(config)
        self.html_parser = HtmlBs4Parser()

    def collect(self):
        """
        Collect the data from state site using http collector

        Returns:
            None
        """
        logger.info(f"Starting {self.__class__.__name__}")
        base_url: HttpUrl = HttpUrl(self.config.collector.network.base_url.strip('/'))
        final_urls: Set[HttpUrl] = self.build_url_list(base_url)

        for url in final_urls:
            self.download(url)
        logger.info(f"Finished {self.__class__.__name__}")

    def download(self, url: HttpUrl):
        """
            Download a file from url and saves to output directory

            Args:
                 url (HttpUrl): url to download

            Returns:
                None
        """
        try:
            logger.info(f"Downloading for {url}")
            response = self.client.get(url)
            logger.info(f"Response status {response.status_code} from url: {url}")
            response.raise_for_status()

            file_hash = hashlib.sha256(response.content).hexdigest()
            file_path: Path = Path(f"{self.output_dir}/{file_hash}.{self.config.collector.output.raw_file_ext}")

            file_path.write_bytes(response.content)
            logger.info(f"Downloaded {url} to {file_path}")

        except Exception as e:
            logger.exception(f"Download failed for {url}: {e}")


    def build_url_list(self, base_url: HttpUrl) -> Set[HttpUrl]:
        """
            Build url list to download the docs from the site.
            The function will extract the links until the scrape levels described in config using
            level_pattern attribute. If the save_raw attribute is set to True, the function will
            return set of links else continue for next level iteration.

            Args:
                 base_url (str): base url of state site

            Returns:
                Set[str]: url list

        """
        logger.info(f"Building url list for {base_url}")
        scrape_levels: List[ScrapeLevelConfig] = self.config.collector.scrape_levels
        logger.info(f"Levels to scrape: {len(scrape_levels)}")
        url: HttpUrl = HttpUrl(f"{base_url}{scrape_levels[0].entry_path}")
        current_urls: Set[HttpUrl] = {url}

        for level in scrape_levels:
            logger.info(f"Scraping level: {level.name}")
            next_level_urls: Set[HttpUrl] = set()

            for url in current_urls:
                response = self.fetch_response(url)
                if response.text is None:
                    continue

                extracted = self.html_parser.extract_links_with_pattern(
                    base_url=url,
                    html=response.text,
                    pattern=level.link_pattern,
                )

                next_level_urls.update(extracted)

            logger.info(f"Collected {len(next_level_urls)} URLs at level {level.name}")

            # If this level is final raw level → return links
            if level.save_raw:
                return next_level_urls

            # Otherwise continue to next level
            current_urls = next_level_urls
        logger.info(f"Finished building url list for {base_url}")
        return current_urls
