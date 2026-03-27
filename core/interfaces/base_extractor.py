from abc import ABC, abstractmethod
import os
from pathlib import Path
from typing import List, Optional

from packaging.metadata import Metadata

from enums import HeadingTagsEnum, DocumentStatusEnum
from models import OutputData
from models.output_data import HeadingTag, HeadingTagAttributes, Section


class BaseExtractor(ABC):
    @abstractmethod
    def extract(self) -> list[OutputData]:
        pass

    def _list_input_files(self, input_dir: Path, file_ext: str) -> List[Path]:
        """
            Provides the list of input files to be processed filtering files
            matching the extension in config

            Args:
                input_dir: Directory containing the input files.
                file_ext: File extension to filter files with.

            Returns:
                List of input files to be processed.
        """
        return [
            Path(os.path.join(input_dir, f))
            for f in os.listdir(input_dir)
            if f.endswith(file_ext)
        ]

    def _safe_xpath(self, node, xpath_expr: str, join: bool = False) -> Optional[str]:
        result = node.xpath(xpath_expr)

        if not result:
            return None

        if join:
            return " ".join([r.strip() for r in result if r.strip()])

        return result[0].strip()

    # def _build_output(self, : str, ag) -> Optional[OutputData]:
    #     OutputData(
    #         metadata=Metadata(
    #             heading_tags=[
    #                 HeadingTag(
    #                     level=1,
    #                     attributes=HeadingTagAttributes(
    #                         tag=HeadingTagsEnum.TITLE,
    #                         text=title
    #                     ),
    #                 ),
    #                 HeadingTag(
    #                     level=2,
    #                     attributes=HeadingTagAttributes(
    #                         tag=HeadingTagsEnum.AGENCY,
    #                         text=agency
    #                     ),
    #                 ),
    #                 HeadingTag(
    #                     level=3,
    #                     attributes=HeadingTagAttributes(
    #                         tag=HeadingTagsEnum.CHAPTER,
    #                         text=chapter
    #                     ),
    #                 )
    #             ],
    #             citation=citation,
    #         ),
    #         section=Section(
    #             heading=heading,
    #             paragraphs=paragraphs
    #         ),
    #         authority=authority,
    #         history=history,
    #         doc_status=DocumentStatusEnum.from_string(status)
    #     ))
