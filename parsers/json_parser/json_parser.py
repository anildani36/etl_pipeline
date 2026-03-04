import json
from pathlib import Path

from core.interfaces.base_parser import BaseParser


class JsonParser(BaseParser):
    def __init__(self):
        pass

    def parse(self, filename: Path) -> dict:
        with open(filename, "r") as f:
            return json.load(f)
