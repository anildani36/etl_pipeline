import logging
from email.quoprimime import unquote
from pathlib import Path

from pydantic import HttpUrl
from typing_extensions import override

from collection.http_collector import HttpCollector
from core.registry import register
from models import PipelineConfig

logger = logging.getLogger(__name__)


@register("collector", "virginia_admin")
class VirginiaCollector(HttpCollector):

    def __init__(self, config: PipelineConfig):
        super().__init__(config)

    # @override
    # def _generate_file_path_from_url(self, url: HttpUrl) -> Path:
    #     logger.info(f"{self.__class__.__name__} - Generating file path for url: {url}")
    #     file_name = unquote("_".join(url.path.strip("/").split("/")[1:]))
    #     logger.info(f"{self.__class__.__name__} - File name generated: {file_name}")
    #     return Path(f"{self.output_dir}/{file_name}.{self.config.collector.output.raw_file_ext}")
