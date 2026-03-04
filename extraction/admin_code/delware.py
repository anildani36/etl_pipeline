import traceback
from pathlib import Path
import re
from typing import List, Dict, Any, Optional

from core.interfaces.base_extractor import BaseExtractor
from core.registry import register
from enums import HeadingTagsEnum, DocumentStatusEnum
from models import PipelineConfig, OutputData, Metadata
from models.output_data import HeadingTagAttributes, HeadingTag, Section, Paragraph
from parsers.html_parser import HtmlLxmlTreeParser
from parsers.pdf_parser.pymupdf_parser import PyMuPDFParser


@register("extractor", "delaware_admin")
class DelawareExtractor(BaseExtractor):

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.html_parser = HtmlLxmlTreeParser()
        self.pdf_parser = PyMuPDFParser()

    def extract(self) -> list[OutputData]:
        input_files = self._list_input_files(
            Path(self.config.extractor.input.input_dir),
            self.config.extractor.input.file_ext,
        )

        extracted_data: list[OutputData] = []

        for file_path in input_files:
            try:
                lines = self.pdf_parser.parse(file_path)
                title, chapter, regulation = self._extract_hierarchy(lines)
                cleaned_lines = self._clean_parsed_text(lines)

                sections = self._parse_sections(
                    cleaned_lines, title, chapter, regulation
                )

                extracted_data.extend(sections)

            except Exception as e:
                print(f"{file_path}: {e}")

        return extracted_data

    def _parse_sections(
            self,
            lines: list[str],
            title: str,
            chapter: str,
            regulation: str,
    ) -> list[OutputData]:

        prefix_pattern = re.compile(r'^(\d+(\.\d+)+)$')
        section_pattern = re.compile(r'^(\d+\.0)$')

        sections: list[OutputData] = []

        current_heading = None
        current_paragraphs: list[Paragraph] = []
        current_item: Paragraph | None = None

        for i, line in enumerate(lines):

            if self._should_skip_line(line):
                continue

            # ---------------------------
            # New Section
            # ---------------------------
            if section_pattern.match(line):
                sections += self._flush_section(
                    current_heading,
                    current_paragraphs,
                    current_item,
                    title,
                    chapter,
                    regulation,
                )

                current_heading = self._build_heading(line, lines, i)
                current_paragraphs = []
                current_item = None
                continue

            # ---------------------------
            # Paragraph Prefix
            # ---------------------------
            prefix_match = prefix_pattern.match(line)
            if prefix_match:
                if current_item:
                    current_paragraphs.append(current_item)

                current_item = self._create_paragraph(prefix_match.group(1))
                continue

            # ---------------------------
            # Paragraph Text
            # ---------------------------
            if current_item:
                current_item.text += (" " if current_item.text else "") + line

        # Final flush
        sections += self._flush_section(
            current_heading,
            current_paragraphs,
            current_item,
            title,
            chapter,
            regulation,
        )

        return sections


    def _extract_hierarchy(self, lines: list) -> tuple[str | None, str | None, str | None]:
        title = None
        chapter = None
        regulation = None

        for i, line in enumerate(lines[:5]):  # Metadata always near top
            # Normalize whitespace
            clean_line = line.replace("\xa0", " ").strip()

            if not clean_line:
                continue

            if clean_line.startswith("TITLE"):
                title = clean_line.split('\n')[0]

            elif re.match(r"^\d{3}\s", clean_line):
                if chapter is None:
                    chapter = line.strip()
                else:
                    regulation = line.strip()

        return title, chapter, regulation

    def _generate_citation(self, title: str, regulation: str, section_heading: str) -> Optional[str]:
        """
        Generates DE Admin citations to the strict format.
        Example: '6 DE Admin. Code § 103-1'

        Args:
            title: Title of the section.
            regulation: Regulation of the section.
            section_heading: Section heading.

        Returns:
            Citation string.
        """
        title_number = None
        regulation_number = None
        section_number = None

        title_match = re.match(r"^TITLE\s+(\d+)\s", title)
        if title_match:
            title_number = title_match.group(1)

        reg_match = re.match(r"^(\d+)\s", regulation)
        if reg_match:
            regulation_number = reg_match.group(1)

        section_match = re.match(r"^(\d+)\.0\s", section_heading)
        if section_match:
            section_number = section_match.group(1)

        # Format: [Title] DE Admin. Code § [Regulation]-[Section] or [Title] DE Admin. Code § [Section]
        # Return formatted string
        if not title_number:
            return None
        if not regulation_number:
            citation = f"{title_number} DE Admin. Code § {section_number}"
        else:
            citation = f"{title_number} DE Admin. Code § {regulation_number}-{section_number}"

        return  citation

    def _clean_parsed_text(self, lines: list[str]) -> list[str]:
        return [line for item in lines for line in item.split('\n')]

    def _build_heading(self, line: str, lines: list[str], index: int) -> str:
        if index + 1 < len(lines):
            return f"{line} {lines[index + 1]}"
        return line

    def _create_paragraph(self, prefix: str) -> Paragraph:
        return Paragraph(
            level=prefix.count('.'),
            prefix=f"{prefix}.",
            text=""
        )

    def _flush_section(
            self,
            heading: str | None,
            paragraphs: list[Paragraph],
            current_item: Paragraph | None,
            title: str,
            chapter: str,
            regulation: str,
    ) -> list[OutputData]:

        if not heading:
            return []

        if current_item:
            paragraphs.append(current_item)

        citation = self._generate_citation(title, regulation, heading)

        return [
            self._build_output(
                title,
                chapter,
                regulation,
                heading,
                paragraphs,
                citation,
            )
        ]

    def _build_output(
            self,
            title: str,
            chapter: str,
            regulation: str,
            heading: str,
            paragraphs: list[Paragraph],
            citation: str,
    ) -> OutputData:

        return OutputData(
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
                    HeadingTag(
                        level=3,
                        attributes=HeadingTagAttributes(
                            tag=HeadingTagsEnum.REGULATION,
                            text=regulation
                        ),
                    )
                ],
                citation=citation,
            ),
            section=Section(
                heading=heading,
                paragraphs=paragraphs,
            ),
            authority=None,
            history=None,
            doc_status=DocumentStatusEnum.from_string("current"),
        )

    def _should_skip_line(self, line: str) -> bool:
        if not line:
            return True
        if line.startswith("TITLE"):
            return True
        if "DELAWARE ADMINISTRATIVE CODE" in line:
            return True
        if line.isdigit():
            return True
        return False