from core.interfaces.base_parser import BaseParser
from models.pipeline_config import PipelineConfig


class XmlParser(BaseParser):
    def __init__(self, config: PipelineConfig):
        self.config = config

    def parse(self, filename: str):
        pass
