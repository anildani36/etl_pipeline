import re
from pathlib import Path

from lxml import html

from core.interfaces.base_extractor import BaseExtractor
from core.registry import register
from enums.document_status_enum import DocumentStatusEnum
from enums.heading_tags_enum import HeadingTagsEnum
from models import PipelineConfig, OutputData
from models.output_data import Section, Metadata, Paragraph, HeadingTag, HeadingTagAttributes
from parsers.html_parser import HtmlLxmlTreeParser


@register("extractor", "virginia_admin")
class VirginiaExtractor(BaseExtractor):

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.html_parser = HtmlLxmlTreeParser()

    def extract(self) -> list[OutputData]:
        input_files = self._list_input_files(
            Path(self.config.extractor.input.input_dir),
            self.config.extractor.input.file_ext,
        )

        extracted_data: list[OutputData] = []

        for file_path in input_files:
            try:
                # Parser JSON from raw data file
                tree = self.html_parser.parse(file_path)

                # Extract the required fields from parsed tree
                # article: html.HtmlElement = tree.xpath("//article[@id='admincode']")[0]
                article = self.html_parser.get_elements_by_xpath(tree, "//article[@id='admincode']")[0]

                # Metadata
                # title: str = tree.xpath("//section[@class='breadcrumbs']//a[contains(@href,'/title')][1]/text()")[0]
                # agency: str = tree.xpath("//section[@class='breadcrumbs']//a[contains(@href,'/agency')]/text()")[0]
                # chapter: str = tree.xpath("//section[@class='breadcrumbs']//a[contains(@href,'/chapter')]/text()")[0]
                title: str = self.html_parser.get_element_text(article, "//section[@class='breadcrumbs']//a[contains(@href,'/title')][1]")[0]
                agency: str = self.html_parser.get_element_text(article,"//section[@class='breadcrumbs']//a[contains(@href,'/agency')]")[0]
                chapter: str = self.html_parser.get_element_text(article,"//section[@class='breadcrumbs']//a[contains(@href,'/chapter')]")[0]

                # Section Heading
                heading: str = article.xpath("./h2/text()")[0].strip()
                citation, heading_text = heading.split(".", 1)

                # Get document status
                status: str = self.get_doc_status(heading)

                # Normalize citation
                citation: str = self.normalize_citation(citation)
                heading = f"{citation}.{heading_text.strip('.')}" if status == DocumentStatusEnum.CURRENT.value else citation

                # Body paragraphs
                body_elements = article.xpath(
                    ".//section[contains(@class,'body')]//p[starts-with(@class, 'sect')]"
                )
                paragraphs: list[Paragraph] = self.get_paragraphs_from_elements(body_elements)

                authority = article.xpath(".//p[@data-field='authority']")
                history = article.xpath(".//p[@data-field='historicalNotes']")

                # De-structure authority and history
                if authority and status == DocumentStatusEnum.CURRENT.value:
                    auth_clean = self.html_parser.clean_inline(authority[0])
                    authority = "".join(auth_clean.itertext()).strip()
                else:
                      authority = None
                if history:
                    hist_clean = self.html_parser.clean_inline(history[0])
                    history = "".join(hist_clean.itertext()).strip()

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
                                    tag=HeadingTagsEnum.AGENCY,
                                    text=agency
                                ),
                            ),
                            HeadingTag(
                                level=3,
                                attributes=HeadingTagAttributes(
                                    tag=HeadingTagsEnum.CHAPTER,
                                    text=chapter
                                ),
                            )
                        ],
                        citation=citation,
                    ),
                    section=Section(
                        heading=heading,
                        paragraphs=paragraphs
                    ),
                    authority=authority,
                    history=history,
                    doc_status=DocumentStatusEnum.from_string(status)
                ))

            except Exception as e:
                print(f"{file_path}: {e}")
        return extracted_data

    def get_paragraphs_from_elements(self, elements) -> list[Paragraph]:
        paragraphs = []

        # Mapping table for classes to levels
        class_map = {
            "sectind": 0,
            "sectbi": 1,
            "sectbi2": 2,
            "sectbi3": 3,
            "sectbi4": 4
        }

        # Regex for prefix: handles "A.", "(1)", "a.", "(a)", "1.", etc.
        # It captures the marker at the very start of the text
        prefix_pattern = r"^(\(?[A-Za-z0-9]+\)?\.?)\s+(.*)"

        for el in elements:
            # Get class and text
            cls = el.get("class", "sectind")
            raw_text = "".join(el.xpath(".//text()")).strip()

            if not raw_text:
                continue

            # Determine Level
            level = class_map.get(cls, 0)

            # Split prefix from body
            match = re.match(prefix_pattern, raw_text)
            if match:
                prefix = match.group(1)
                text = match.group(2)
            else:
                # Fallback if no clear prefix is found
                prefix = ""
                text = raw_text

            paragraphs.append(Paragraph(
                level=level,
                prefix=prefix,
                text=text
            ))

        return paragraphs

    def normalize_citation(self, citation_header: str) -> str:
        """
        Normalizes VAC citations to the strict format 18 VAC 110-20-630.
        Example: '18VAC110-20-63' -> '18 VAC 110-20-630'
        """
        # Format: [Title]VAC[Agency]-[Chapter]-[Section]
        pattern = r"(\d+)VAC(\d+)-(\d+)-(\d+).*"

        match = re.search(pattern, citation_header.strip())
        if not match:
            # Return original or handle error if format is completely unrecognized
            return citation_header

        # Extract parts and convert to integers for padding
        title_part = int(match.group(1))
        agency_part = int(match.group(2))
        chapter_part = int(match.group(3))
        section_part = int(match.group(4))

        # Return formatted string
        return f"{title_part} VAC {agency_part}-{chapter_part}-{section_part}"

    def get_doc_status(self, heading: str) -> str:
        """
            Check the document status for repealed, transferred or removed documents.

            Args:
                 heading (str): Heading of the document.

            Returns:
                str: Status of the document.
        """
        pattern = r"\d+VAC\d+-\d+-\d+\.\s+\((Repealed|Transferred|Removed)\.\)"

        match = re.search(pattern, heading.strip(), re.IGNORECASE)
        if not match:
            # Return original or handle error if format is completely unrecognized
            return DocumentStatusEnum.CURRENT.value

        return str(match.group(1).strip().lower())
