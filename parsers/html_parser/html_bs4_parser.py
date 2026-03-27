import logging
import re
from pathlib import Path
from typing import Set
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from pydantic import HttpUrl

from parsers.html_parser.html_parser import HtmlParser

logger = logging.getLogger(__name__)


class HtmlBs4Parser(HtmlParser):

    def parse(self, filename: Path):
        pass

    def extract_links_with_pattern(self, base_url: HttpUrl, html: str, pattern: re.Pattern) -> Set[HttpUrl]:
        logger.info(
            f"{self.__class__.__name__} - Starting hyperlink extraction from html response for pattern {pattern}")
        soup = BeautifulSoup(html, "html.parser")
        links: Set[HttpUrl] = set()

        for tag in soup.find_all("a", href=True):
            href: str = tag["href"].strip()

            if re.match(pattern, href):
                absolute_url: HttpUrl = HttpUrl(urljoin(str(base_url), href))
                links.add(absolute_url)
        logger.info(
            f"{self.__class__.__name__} - Hyperlink extraction from html response for pattern {pattern} completed successfully")
        return links
