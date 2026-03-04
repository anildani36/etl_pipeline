from core.registry import get_component
from core.bootstrap import initialize_registry
from models import OutputData
from models.pipeline_config import PipelineConfig


class Pipeline:

    def __init__(self, config: PipelineConfig):
        self.config = config
        initialize_registry() # Init Registry

    def run(self):
        collector_cls = get_component("collector", self.config.collector.name)
        # extractor_cls = get_component("extractor", self.config.extractor.name)
        # transformer_cls = get_component("transformer", self.config.transformer.name)

        collector = collector_cls(self.config)
        # extractor = extractor_cls(self.config)
        # transformer = transformer_cls(self.config)

        collector.collect()
        # extracted_data: list[OutputData] = extractor.extract()
        # transformer.transform(extracted_data)

