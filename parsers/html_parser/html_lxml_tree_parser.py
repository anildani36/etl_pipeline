import os
from pathlib import Path

from lxml import html, etree

from parsers.html_parser.html_parser import HtmlParser


class HtmlLxmlTreeParser(HtmlParser):

    def parse(self, filename: Path | str):
        """
        Parses HTML from either a local file path or a raw string.
        """
        # 1. Check if the input is a path to an existing file
        if os.path.exists(filename) and os.path.isfile(filename):
            try:
                return html.parse(filename)
            except Exception as e:
                # Fallback or log error if file is corrupted
                raise ValueError(f"Failed to parse file at {filename}: {e}")

        # 2. If not a file, treat it as a raw HTML string
        try:
            return html.fromstring(filename)
        except Exception as e:
            raise ValueError(f"Provided string is not valid HTML: {e}")

    def clean_inline(self, element: etree):
        """
        Remove <a> but preserve children.
        Keep <b>, <i>, <u>, <strong>, <em>
        """
        for link in element.xpath(".//a"):
            link.drop_tag()  # removes <a> but keeps inner content
        return element
