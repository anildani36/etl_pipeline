from pathlib import Path
from typing import List

import fitz  # PyMuPDF

from parsers.pdf_parser import PdfParser


class PyMuPDFParser(PdfParser):
    def __init__(self):
        pass

    def parse(self, file_path: Path) -> List[str]:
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

        return lines
