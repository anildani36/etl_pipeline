import hashlib
from pathlib import Path
from typing import Set, List

from collection.http_collector import HttpCollector
from core.registry import register
from models import ScrapeLevelConfig
from parsers.html_parser import HtmlBs4Parser


@register("collector", "maryland_admin")
class MarylandCollector(HttpCollector):

    def __init__(self, config):
        super().__init__(config)
        self.html_parser = HtmlBs4Parser()

    def collect(self):
        """
        Collect the data from state site using http collector

        Returns:
            None
        """
        base_url: str = self.config.collector.network.base_url
        final_urls: Set[str] = self.build_url_list(base_url)
        print(final_urls)
        # for url in final_urls:
        #     self.download(url)

    def download(self, url: str):
        """
            Download a file from url and saves to output directory

            Args:
                 url (str): url to download

            Returns:
                None
        """
        try:
            response = self.client.get(url)
            response.raise_for_status()

            file_hash = hashlib.sha256(response.content).hexdigest()
            file_path: Path = self.output_dir / f"{file_hash}.{self.config.collector.output.raw_file_ext}"

            file_path.write_bytes(response.content)
            print(f"Downloaded {url} to {file_path}")

        except Exception as e:
            print(f"Download failed for {url}: {e}")
            return None

    def build_url_list(self, base_url: str) -> Set[str]:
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
        scrape_levels: List[ScrapeLevelConfig] = self.config.collector.scrape_levels
        print(f"Levels to scrape: {len(scrape_levels)}")
        url: str = f"{base_url.strip('/')}{scrape_levels[0].entry_path}"
        current_urls: Set[str] = {url}

        for level in scrape_levels:
            print(f"Scraping level: {level.name}")
            next_level_urls: Set[str] = set()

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

            print(f"Collected {len(next_level_urls)} URLs at level {level.name}")

            # If this level is final raw level → return links
            if level.save_raw:
                return next_level_urls

            # Otherwise continue to next level
            current_urls = next_level_urls

        return current_urls
