from pathlib import Path

from lxml import etree

from core.interfaces.base_transformer import BaseTransformer
from core.registry import register
from models import PipelineConfig, OutputData
from models.output_data import HeadingTag
from storage import FileStorage
from xml.validator import XmlValidator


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
            Transforms the extracted data from pydantic model to xml tree and
            writes it to local storage as xml file

            Args:
                extracted_data (list[OutputData]): list of extracted data by extractor
                        in pydantic model format

            Returns:
                None
        """
        for data in extracted_data:
            filename = Path(f"{self.output_dir}{data.metadata.citation}.{self.config.transformer.output.file_ext}")

            # 1. Create the Root
            root = etree.Element("regulation")

            # 2. Metadata Block
            meta = etree.SubElement(root, "metadata")
            heading_tags: list[HeadingTag] = data.metadata.heading_tags
            for tag in heading_tags:
                etree.SubElement(meta, tag.attributes.tag.value).text = tag.attributes.text
            etree.SubElement(meta, "citation").text = data.metadata.citation.strip('.')

            # 3. Section Block
            section_el = etree.SubElement(root, "section")
            etree.SubElement(section_el, "heading").text = data.section.heading.strip()

            # 4. Section body and Paragraph Generation
            body_el = etree.SubElement(section_el, "body")
            for para in data.section.paragraphs:
                # Create paragraph with attributes
                para_el = etree.SubElement(body_el, "paragraph", level=str(para.level))

                # Add prefix and text elements
                if para.prefix:
                    etree.SubElement(para_el, "prefix").text = para.prefix
                etree.SubElement(para_el, "text").text = para.text

            # 5. Authority and History
            etree.SubElement(section_el, "authority").text = data.authority
            etree.SubElement(section_el, "history").text = data.history if data.history != "" else "Not Available"

            # Validate XML Tree against XSD
            if not self.validator.validate(root):
                filename = Path(f"{self.error_dir}/{filename}")

            # Pass the Element object to storage
            self.file_storage.save_xml(
                root_element=root,
                filename=filename
            )
