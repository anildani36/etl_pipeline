import logging

from core.bootstrap import initialize_registry
from core.registry import get_component
from models import OutputData
from models.pipeline_config import PipelineConfig

logger = logging.getLogger(__name__)


class Pipeline:

    def __init__(self, config: PipelineConfig):
        self.config = config
        initialize_registry()  # Init Registry

    def run(self):
        logger.info(f"Pipeline started for {self.config.project.name} version {self.config.project.version}")

        logger.info("Initializing pipeline registry ...")
        collector_cls = get_component(category="collector", name=self.config.collector.name)
        extractor_cls = get_component(category="extractor", name=self.config.extractor.name)
        transformer_cls = get_component(category="transformer", name=self.config.transformer.name)

        collector = collector_cls(self.config)
        extractor = extractor_cls(self.config)
        transformer = transformer_cls(self.config)
        logger.info("Pipeline registry initialized successfully.")

        logger.info(f"Starting collector: {self.config.collector.name}")
        collector.collect()
        logger.info(f"Collector {self.config.collector.name} completed successfully.")

        logger.info(f"Starting extractor: {self.config.extractor.name}")
        extracted_data: list[OutputData] = extractor.extract()
        logger.info(f"Extractor {self.config.extractor.name} completed successfully.")

        logger.info(f"Starting transformer: {self.config.transformer.name}")
        transformer.transform(extracted_data)
        logger.info(f"Transformer {self.config.transformer.name} completed successfully.")

        logger.info(f"Pipeline completed for {self.config.project.name} version {self.config.project.version}")
