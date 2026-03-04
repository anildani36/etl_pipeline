import re
import logging
from pathlib import Path
from typing import List, Dict

from lxml import etree

from core.interfaces.base_extractor import BaseExtractor
from core.registry import register
from enums.document_status_enum import DocumentStatusEnum
from enums.heading_tags_enum import HeadingTagsEnum
from models import PipelineConfig, OutputData
from models.output_data import Section, Metadata, Paragraph, HeadingTag, HeadingTagAttributes
from parsers.html_parser import HtmlLxmlTreeParser
from parsers.json_parser import JsonParser

logger = logging.getLogger(__name__)

@register("extractor", "kentucky_admin")
class KentuckyExtractor(BaseExtractor):

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.json_parser = JsonParser()
        self.html_parser = HtmlLxmlTreeParser()

    def extract(self) -> List[OutputData]:
        logger.info(f"Starting {self.__class__.__name__}")
        input_files: list[Path] = self._list_input_files(
            Path(self.config.extractor.input.input_dir),
            self.config.extractor.input.file_ext
        )

        extracted_data: List[OutputData] = []

        for file_path in input_files:
            try:
                # Parser JSON from raw data file
                data: dict = self.json_parser.parse(file_path)

                # Extract the required fields from parsed JSON
                title, chapter = self._parse_regulation_headings(data.get("regulation", {}))
                history, html_body = self._parse_engrossed_content(data.get("detail", {}))
                regulation_status: str = data.get("status", {}).get("name", "Current").lower()

                if not html_body:
                    continue

                citation_header, citation_text, authority, structured_data = self._parse_html_structure(html_body,
                                                                                                        regulation_status)

                # Add extracted data to list structuring in pydantic model
                extracted_data.append(OutputData(
                    metadata=Metadata(
                        heading_tags=[
                            HeadingTag(
                                level=1,
                                attributes=HeadingTagAttributes(
                                    tag=HeadingTagsEnum.TITLE,
                                    text=title
                                ),
                            ),
                            HeadingTag(
                                level=2,
                                attributes=HeadingTagAttributes(
                                    tag=HeadingTagsEnum.CHAPTER,
                                    text=chapter
                                ),
                            ),
                        ],
                        citation=citation_header.strip('.') if citation_header else None,
                    ),
                    section=Section(
                        heading=f"{citation_header} - {citation_text}",
                        paragraphs=structured_data
                    ),
                    authority=authority,
                    history=history,
                    doc_status=DocumentStatusEnum.from_string(regulation_status)
                ))

            except Exception as e:
                logger.exception(f"An error occurred while extracting from {file_path}: {e}")
        logger.info(f"Finished {self.__class__.__name__}")
        return extracted_data

    def _parse_regulation_headings(self, regulation: Dict) -> tuple[str | None, str | None]:
        """
            Extract level 1 and level 2 heading (title, chapter) from JSON

            Args:
                regulation: JSON file containing the regulation heading.

            Returns:
                title, chapter: tuple extracted from the JSON.
        """
        chapter_data: dict = regulation.get("chapter", {})
        title_data: dict = chapter_data.get("title", {})

        title = None
        chapter = None

        if title_data:
            number: str = title_data.get("number")
            cabinet: str = title_data.get("cabinet")
            if number and cabinet:
                title: str = f"Title {number}. {cabinet}"

        if chapter_data:
            number: str = chapter_data.get("number")
            description: str = chapter_data.get("description")
            if number and description:
                chapter: str = f"Chapter {number}. {description}"

        return title, chapter

    def _parse_engrossed_content(self, detail: Dict) -> tuple[str | None, str | None]:
        """
            Extract history and section body from JSON

            Args:
                detail: JSON file containing the details like section body in html format, history.

            Returns:
                history, html_body: tuple extracted from the JSON.
        """
        engrossed: dict = detail.get("engrossed", {})
        html_body: str = engrossed.get("body")
        meta: dict = engrossed.get("metadata", {})
        history: str = meta.get("history")

        return history, html_body

    def _parse_html_structure(self, html_body: str) -> tuple[
        str | None, str | None, str | None, list[Paragraph] | []]:
        """
            Extract citation, section heading, authority and paragraphs in section from JSON

            Args:
                html_body: html string of section body.

            Returns:
                citation_header, citation_text, authority, section_nodes: tuple extracted from the html string.
        """
        tree: etree.ElementTree = self.html_parser.parse(html_body)

        citation_header: str = self._safe_xpath(
            tree,
            "//h1[@class='citation']/span[@class='citation-header']/text()"
        )

        if citation_header:
            citation_header = self.normalize_citation(citation_header)

        citation_text: str = self._safe_xpath(
            tree,
            "//h1[@class='citation']/span[@class='citation-text']/text()"
        )

        authority: str = self._safe_xpath(
            tree,
            "//div[@class='metadata-item' "
            "and @data-metadata-item-type='statutory-authority']"
            "//span[@class='metadata-item-text']/text()"
        )

        section_nodes: List[Paragraph] = self._extract_sections(tree)

        return citation_header, citation_text, authority, section_nodes

    def _extract_sections(self, tree) -> List[Paragraph]:
        """
            Extract level, prefix and corresponding text for the paragraphs

            Args:
                tree: html tree parsed from the html string.

            Returns:
                list of paragraphs extracted from the html string.
        """
        sections = []

        for sec in tree.xpath("//section[@class='section']"):
            level = int(sec.get("data-level", 0))

            prefix = self._safe_xpath(
                sec,
                "./h2[@class='headers']/text()"
            )

            body = self._safe_xpath(
                sec,
                "./span[@class='section-text']//text()",
                join=True
            )

            sections.append(Paragraph(
                level=level,
                prefix=prefix,
                text=body
            ))

        return sections

    def normalize_citation(self, citation_header: str) -> str:
        """
        Normalizes KAR citations to the strict format 001 KAR 001:010.
        Example: '1 KAR 4:005' -> '001 KAR 004:005'
        """
        # Format: [Title] KAR [Chapter]:[Regulation]
        pattern = r"(\d+)\s+KAR\s+(\d+):(\d+)"

        match = re.search(pattern, citation_header.strip())
        if not match:
            # Return original or handle error if format is completely unrecognized
            return citation_header

        # Extract parts and convert to integers for padding
        title_part = int(match.group(1))
        chapter_part = int(match.group(2))
        reg_part = int(match.group(3))

        # Return formatted string with 3-digit zero padding
        return f"{title_part:03d} KAR {chapter_part:03d}:{reg_part:03d}"
