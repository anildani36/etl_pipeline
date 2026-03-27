import logging
from pathlib import Path

from lxml import etree
from core.interfaces import BaseValidator

logger = logging.getLogger(__name__)

class XmlValidator(BaseValidator):
    """
        Validates XML documents against a specific XML Schema Definition (XSD).

        This class handles the loading of XSD files and provides an interface
        to verify if an XML tree structure conforms to the defined schema rules.
    """


    def __init__(self, xsd_path: Path):
        """
            Initializes the XmlValidator and compiles the XSD schema.

            Args:
                xsd_path (Path): The file system path to the .xsd schema file.

            Raises:
                etree.XMLSchemaParseError: If the XSD file is malformed.
                FileNotFoundError: If the path provided does not exist.
        """
        logger.info(f"{self.__class__.__name__} - Initializing XmlValidator and loading XSD file")
        with open(xsd_path, "rb") as f:
            schema_root = etree.XML(f.read())
        self.schema = etree.XMLSchema(schema_root)

    def validate(self, tree: etree.Element) -> bool:
        """
            Validates a provided XML element tree against the loaded schema.

            Args:
                tree (etree.Element): The XML element or tree to be validated.

            Returns:
                bool: True if the XML conforms to the schema, False otherwise.
        """
        logger.info(f"{self.__class__.__name__} - Validating XmlValidator against schema")
        return self.schema.validate(tree)