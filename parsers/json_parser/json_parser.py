import json
import logging
from pathlib import Path

from core.interfaces import BaseParser

logger = logging.getLogger(__name__)


class JsonParser(BaseParser):
    def __init__(self):
        pass

    def parse(self, file_path: Path) -> dict:
        logger.info(f"{self.__class__.__name__} - Starting JOSN parse for file: {file_path}")
        with open(file_path, "r") as f:
            logger.info(f"{self.__class__.__name__} - JSON parse successfully completed for file: {file_path}")
            return json.load(f)
