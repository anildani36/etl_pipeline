import json
from pathlib import Path

from lxml import etree


class FileStorage:

    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)


    def save_json(self, json_data: dict, file_path: Path):
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)

    def save_xml(self, root_element: etree.Element, filename: Path):

        # Wrap the root element in an ElementTree object
        tree = etree.ElementTree(root_element)

        # Write directly to the file path
        tree.write(
            str(filename),
            pretty_print=True,
            xml_declaration=True,
            encoding="UTF-8"
        )