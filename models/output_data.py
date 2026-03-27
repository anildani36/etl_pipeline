from dataclasses import field
from typing import List, Optional

from pydantic import BaseModel, model_validator, ConfigDict, Field

from enums import DocumentStatusEnum
from enums.heading_tags_enum import HeadingTagsEnum


class OutputData(BaseModel):
    metadata: Metadata
    section: Section
    authority: Optional[str] = None
    history: Optional[str] = None
    doc_status: DocumentStatusEnum = DocumentStatusEnum.CURRENT

    @model_validator(mode='after')
    def append_collector_to_paths(self) -> 'OutputData':
        """
        Dynamically appends repealed, removed, etc. indicators in section heading
        after the model is initialized.
        """
        if self.doc_status != DocumentStatusEnum.CURRENT:
            status_label = f"[{self.doc_status.value.capitalize()}]"

            # 1. Update Section Heading
            self.section.heading = f"{self.section.heading} {status_label}"
            # 2. Update or Create the first Paragraph
            if self.section.paragraphs:
                # If paragraphs exist, prepend/set the status in the first one
                self.section.paragraphs[0].text = f"{self.section.paragraphs[0].text} {status_label}"
            else:
                # If the list is empty, create a new Paragraph object
                self.section.paragraphs.append(
                    Paragraph(
                        level=0,
                        prefix="",
                        text=status_label
                    )
                )

        return self

    model_config = ConfigDict(str_strip_whitespace=True)


class Paragraph(BaseModel):
    level: int
    prefix: str
    text: Optional[str] = None


class Section(BaseModel):
    heading: str
    paragraphs: List[Paragraph] = field(default_factory=list)


class Metadata(BaseModel):
    heading_tags: list[HeadingTag] = field(default_factory=list)
    citation: str
    toc_sort_key: str = Field(min_length=48, max_length=48)


class HeadingTag(BaseModel):
    level: int
    attributes: HeadingTagAttributes


class HeadingTagAttributes(BaseModel):
    tag: HeadingTagsEnum
    text: str
