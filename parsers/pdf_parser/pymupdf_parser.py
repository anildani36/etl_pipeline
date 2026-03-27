import logging
from pathlib import Path
from typing import List

import fitz  # PyMuPDF

from parsers.pdf_parser import PdfParser

logger = logging.getLogger(__name__)


class PyMuPDFParser(PdfParser):
    def __init__(self):
        pass

    def parse(self, file_path: Path) -> List[str]:
        logger.info(f"{self.__class__.__name__} - Starting PDF parse for file: {file_path}")
        doc = fitz.open(file_path)
        lines: List[str] = []

        for page in doc:
            blocks = sorted(page.get_text("blocks"), key=lambda b: (b[1], b[0]))

            for block in blocks:
                if block[6] != 0:
                    continue

                text = block[4:-2]
                if text:
                    lines.extend(text)
        logger.info(f"{self.__class__.__name__} - PDF parse successfully completed for file: {file_path}")
        return lines
