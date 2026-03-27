import logging
import os
import traceback
from pathlib import Path

from lxml import html, etree
from typing import List, Optional, Union
from parsers.html_parser.html_parser import HtmlParser

logger = logging.getLogger(__name__)


class HtmlLxmlTreeParser(HtmlParser):

    def parse(self, file_path: Path | str) -> html.HtmlElement:
        """
            Parses HTML from either a local file path or a raw string.

            Args:
                file_path (Path | str): Path to the HTML file.

            Returns:
                etree.ElementTree: The parsed html tree.
        """
        logger.info(f"{self.__class__.__name__} - Checking is the input type is a file or a html string ...")
        # 1. Check if the input is a path to an existing file
        if os.path.exists(file_path) and os.path.isfile(file_path):
            logger.info(f"{self.__class__.__name__} - File {file_path} exists, parsing as file")
            try:
                return html.parse(file_path)
            except Exception as e:
                logger.exception(f"{self.__class__.__name__} - Failed to parse file at {file_path}: {e}")
                logger.error(f"{self.__class__.__name__} - Trackback: {traceback.format_exc()}")
                # Fallback or log error if file is corrupted
                raise ValueError(f"{self.__class__.__name__} - Failed to parse file at {file_path}: {e}")

        # 2. If not a file, treat it as a raw HTML string
        try:
            logger.info(f"{self.__class__.__name__} - File {file_path} does not exists, parsing as html string")
            return html.fromstring(file_path)
        except Exception as e:
            logger.exception(f"{self.__class__.__name__} - Failed to parse file at {file_path}: {e}")
            logger.error(f"{self.__class__.__name__} - Trackback: {traceback.format_exc()}")
            raise ValueError(f"{self.__class__.__name__} - Provided string is not valid HTML: {e}")

    def clean_inline(self, element: html.HtmlElement) -> html.HtmlElement:
        """
            Remove <a> but preserve children.
            Keep <b>, <i>, <u>, <strong>, <em>

            Args:
                element (etree.ElementTree): Element to remove <a>

            Returns:
                etree.ElementTree: Element with removed <a>
        """
        logger.info(f"{self.__class__.__name__} - Cleaning inline element")
        for link in element.xpath(".//a"):
            link.drop_tag()  # removes <a> but keeps inner content
        logger.info(f"{self.__class__.__name__} - Cleaning inline element completed successfully")
        return element

    # Define a Type Alias for cleaner signatures
    # LxmlElement = Union[etree._Element, etree._ElementTree]

    def get_elements_by_xpath(self, element: html.HtmlElement, query: str) -> List[html.HtmlElement]:
        """Returns a list of elements, ensuring we always return a list."""
        return element.xpath(query)

    def get_element_text(self, element: html.HtmlElement, query: str, default: str = "") -> str:
        """Safely extracts text from the first match of an XPath query."""
        results = element.xpath(query)
        if results and len(results) > 0:
            # result could be an Element or a smart string from /text()
            res = results[0]
            return res.text.strip() if hasattr(res, 'text') and res.text else str(res).strip()
        return default

    def get_subelements(self, element: html.HtmlElement, tag_name: str) -> List[html.HtmlElement]:
        """Returns direct children matching a tag name."""
        return element.findall(f"./{tag_name}")
