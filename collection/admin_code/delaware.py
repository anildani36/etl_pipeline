import logging
from pathlib import Path
from typing import override
from urllib.parse import unquote

from pydantic import HttpUrl

from collection.js_rednered_collector import JsRenderedCollector
from core.registry import register
from models import PipelineConfig

logger = logging.getLogger(__name__)


@register("collector", "delaware_admin")
class DelawareCollector(JsRenderedCollector):

    def __init__(self, config: PipelineConfig):
        super().__init__(config)

    @override
    def _generate_file_path_from_url(self, url: HttpUrl) -> Path:
        logger.info(f"{self.__class__.__name__} - Generating file path for url: {url}")
        file_name = unquote("_".join(url.path.strip("/").split("/")[2:4]))
        logger.info(f"{self.__class__.__name__} - File name generated: {file_name}")
        return Path(f"{self.output_dir}/{file_name}.{self.config.collector.output.raw_file_ext}")
