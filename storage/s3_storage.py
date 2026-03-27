import json
import logging
from pathlib import Path
from typing import List, Set

from lxml import etree
from pydantic import HttpUrl

logger = logging.getLogger(__name__)

class FileStorage:

    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)


    def save_json(self, json_data: dict, file_path: Path):
        logger.info(f"{self.__class__.__name__} - Saving json data to {file_path}")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        logger.info(f"{self.__class__.__name__} - Finished saving json data to {file_path}")


    def save_xml(self, root_element: etree.Element, filename: Path):
        logger.info(f"{self.__class__.__name__} - Saving xml data to {filename}")
        # Wrap the root element in an ElementTree object
        tree = etree.ElementTree(root_element)

        # Write directly to the file path
        tree.write(
            str(filename),
            pretty_print=True,
            xml_declaration=True,
            encoding="UTF-8"
        )
        logger.info(f"{self.__class__.__name__} - Finished saving xml data to {filename}")

    def save_url_list(self, url_list: Set[HttpUrl], file_path: Path):
        logger.info(f"{self.__class__.__name__} - Saving json data to {file_path}")
        with open(f"{self.output_dir}/{file_path}", "w", encoding="utf-8") as f:
            for url in url_list:
                f.write(f'{url}\n')
        logger.info(f"{self.__class__.__name__} - Finished saving url list to {file_path}")
