import logging
from pathlib import Path

from lxml import etree

from core.interfaces import BaseTransformer
from core.registry import register
from models import PipelineConfig, OutputData
from models.output_data import HeadingTag
from storage import FileStorage
from xml_tools.validator import XmlValidator

logger = logging.getLogger(__name__)


@register("transformer", "transformer")
class Transformer(BaseTransformer):

    def __init__(self, config: PipelineConfig):
        self.config = config

        # Output Directories
        self.output_dir = Path(self.config.transformer.output.output_dir)
        self.error_dir = Path(f"{self.config.transformer.output.output_dir}/error")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.error_dir.mkdir(parents=True, exist_ok=True)

        self.validator = XmlValidator(Path(self.config.xsd_path))
        self.file_storage = FileStorage(self.output_dir)

    def transform(self, extracted_data: list[OutputData]):
        """
            Transforms the extracted data from pydantic model to xml_tools tree and
            writes it to local storage as xml_tools file

            Args:
                extracted_data (list[OutputData]): list of extracted data by extractor
                        in pydantic model format

            Returns:
                None
        """
        logger.info(f"{self.__class__.__name__} -  Starting transformer for {self.config.project.name} version {self.config.project.version}")
        for data in extracted_data:
            filename = Path(f"{self.output_dir}/{data.metadata.citation}.{self.config.transformer.output.file_ext}")

            # 1. Create the Root
            logger.info(f"{self.__class__.__name__} -  Creating root element for xml_tools tree")
            root = etree.Element("regulation")

            # 2. Metadata Block
            logger.info(f"{self.__class__.__name__} -  Adding metadata elements to tree")
            meta = etree.SubElement(root, "metadata")
            heading_tags: list[HeadingTag] = data.metadata.heading_tags
            for tag in heading_tags:
                etree.SubElement(meta, tag.attributes.tag.value).text = tag.attributes.text
            logger.info(f"{self.__class__.__name__} -  Adding citation element to tree")
            etree.SubElement(meta, "citation").text = data.metadata.citation.strip('.')

            # 3. Section Block
            logger.info(f"{self.__class__.__name__} -  Adding section element to tree")
            section_el = etree.SubElement(root, "section")
            etree.SubElement(section_el, "heading").text = data.section.heading.strip()

            # 4. Section body and Paragraph Generation
            logger.info(f"{self.__class__.__name__} -  Adding section body and paragraph element to tree")
            body_el = etree.SubElement(section_el, "body")
            for para in data.section.paragraphs:
                # Create paragraph with attributes
                para_el = etree.SubElement(body_el, "paragraph", level=str(para.level))

                # Add prefix and text elements
                if para.prefix:
                    etree.SubElement(para_el, "prefix").text = para.prefix
                etree.SubElement(para_el, "text").text = para.text

            # 5. Authority and History
            logger.info(f"{self.__class__.__name__} -  Adding authority and history element to tree")
            etree.SubElement(section_el, "authority").text = data.authority
            etree.SubElement(section_el, "history").text = data.history if data.history != "" else "Not Available"
            logger.info(f"{self.__class__.__name__} -  XML tree creation completed")

            # Validate XML Tree against XSD
            logger.info(f"{self.__class__.__name__} -  Starting xml_tools tree validation with xsd ...")
            if not self.validator.validate(root):
                logger.error(f"{self.__class__.__name__} -  Error validating xml_tools tree!!!")
                filename = Path(f"{self.error_dir}/{filename}")
            logger.info(f"{self.__class__.__name__} -  XML tree validation with xsd completed")

            # Pass the Element object to storage
            logger.info(f"{self.__class__.__name__} -  Writing xml_tools tree to file: {filename}")
            self.file_storage.save_xml(
                root_element=root,
                filename=filename
            )

            logger.info(
                f"{self.__class__.__name__} -  Transformer for {self.config.project.name} version {self.config.project.version} completed successfully")
