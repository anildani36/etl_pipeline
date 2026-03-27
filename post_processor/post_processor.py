import logging
from typing import List

from core.interfaces import BasePostProcessor
from core.registry import get_component
from models import PipelineConfig
from models.pipeline_config import PostProcessorLevelConfig

logger = logging.getLogger(__name__)


class PostProcessor(BasePostProcessor):

    def __init__(self, config: PipelineConfig):
        self.config = config

    def process(self):
        """
            The function will execute the post-processes until post-processing until the scrape
            levels described in config.

            If the enabled attribute is set to True, the function will execute post-process
            else continue for next level iteration.
        """
        logger.info(
            f"{self.__class__.__name__} -  Starting post processing for {self.config.project.name} version {self.config.project.version}")
        post_process_levels: List[PostProcessorLevelConfig] = self.config.post_processor.levels
        logger.info(f"{self.__class__.__name__} - Levels to post process: {len(post_process_levels)}")

        for level in post_process_levels:
            logger.info(f"{self.__class__.__name__} - Post processor level: {level.name}")

            if not level.enabled:
                logger.warning(f"{self.__class__.__name__} - Post processor level: {level.name} disabled. Skipping ...")
                continue

            level_cls = get_component(category="post_processor", name=level.processor_name)
            post_processor = level_cls(self.config)

            logger.info(f"{self.__class__.__name__} - Post processor level: {level.name} -> {post_processor}")
        logger.info(
            f"{self.__class__.__name__} -  Post processing for {self.config.project.name} version {self.config.project.version} completed successfully")
