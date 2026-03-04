from abc import ABC, abstractmethod
import os
from pathlib import Path
from typing import List, Optional

from models import OutputData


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

