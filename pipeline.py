import logging
from typing import Set

from core.bootstrap import initialize_registry
from core import get_component
from models import OutputData
from models.pipeline_config import PipelineConfig

logger = logging.getLogger(__name__)


class Pipeline:

    def __init__(self, config: PipelineConfig):
        self.config = config
        initialize_registry()  # Init Registry

    def run(self):
        # Initialize registry
        logger.info(f"{self.__class__.__name__} - Pipeline started for {self.config.project.name} version {self.config.project.version}")

        logger.info(f"{self.__class__.__name__} - Initializing pipeline registry ...")
        collector_cls = get_component(category="collector", name=self.config.collector.name)
        extractor_cls = get_component(category="extractor", name=self.config.extractor.name)
        transformer_cls = get_component(category="transformer", name=self.config.transformer.name)

        logger.info(f"{self.__class__.__name__} - Pipeline registry initialized successfully.")

        # Collector
        if self.config.collector.enabled:
            logger.info(f"{self.__class__.__name__} - Starting collector: {self.config.collector.name}")
            collector = collector_cls(self.config)
            collector.collect()
            logger.info(f"{self.__class__.__name__} - Collector {self.config.collector.name} completed successfully.")
        else:
            logger.info(f"{self.__class__.__name__} - Collector {self.config.collector.name} disabled. Skipping collector step ...")

        # Extractor
        extracted_data: Set[OutputData] = set()
        if self.config.extractor.enabled:
            logger.info(f"{self.__class__.__name__} - Starting extractor: {self.config.extractor.name}")
            extractor = extractor_cls(self.config)
            extracted_data: Set[OutputData] = extractor.extract()
            logger.info(f"{self.__class__.__name__} - Extractor {self.config.extractor.name} completed successfully.")
        else:
            logger.info(f"{self.__class__.__name__} - Extractor {self.config.extractor.name} disabled. Skipping extractor step ...")

        # Post Processor
        if self.config.post_processor.enabled:
            logger.info(f"{self.__class__.__name__} - Starting post processor for {self.config.collector.name} with levels {len(self.config.post_processor.levels)}")
            # extractor = extractor_cls(self.config)
            # extracted_data: Set[OutputData] = extractor.extract()
            logger.info(f"{self.__class__.__name__} - Post processor {self.config.extractor.name} completed successfully.")
        else:
            logger.info(
                f"{self.__class__.__name__} - Post processor {self.config.extractor.name} disabled. Skipping post processor step ...")

        # Transformer
        if self.config.transformer.enabled:
            logger.info(f"{self.__class__.__name__} - Starting transformer: {self.config.transformer.name}")
            transformer = transformer_cls(self.config)
            transformer.transform(extracted_data)
            logger.info(f"{self.__class__.__name__} - Transformer {self.config.transformer.name} completed successfully.")
        else:
            logger.info(f"{self.__class__.__name__} - Transformer {self.config.transformer.name} disabled. Skipping transformer step ...")

        logger.info(f"{self.__class__.__name__} - Pipeline completed for {self.config.project.name} version {self.config.project.version}")
        ## End of script
