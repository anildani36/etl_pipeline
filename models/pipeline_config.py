import os
import re
from decimal import Decimal
from pathlib import Path
from typing import Dict, Optional, List, Annotated

from pydantic import BaseModel, model_validator, Field

from enums.post_processor_enum import PostProcessorEnum

Version = Annotated[Decimal, Field(max_digits=5, decimal_places=2)]


class PipelineConfig(BaseModel):
    project: ProjectMetadata
    collector: CollectorConfig
    extractor: ExtractorConfig
    post_processor: PostProcessorConfig
    transformer: TransformerConfig
    xsd_path: Path

    @model_validator(mode='after')
    def append_collector_to_paths(self) -> 'PipelineConfig':
        """
        Dynamically appends the collector name to output directories
        after the model is initialized.
        """
        self.collector.output.output_dir = os.path.join(self.collector.output.output_dir, self.collector.name)
        self.transformer.output.output_dir = os.path.join(self.transformer.output.output_dir, self.collector.name)
        self.extractor.input.input_dir = os.path.join(self.extractor.input.input_dir, self.collector.name)

        return self


class ProjectMetadata(BaseModel):
    name: str
    version: Version
    description: str


class CollectorConfig(BaseModel):
    enabled: bool
    name: str
    network: NetworkConfig
    scrape_levels: List[ScrapeLevelConfig]
    output: CollectorOutputConfig


class ExtractorConfig(BaseModel):
    enabled: bool
    name: str
    input: ExtractorInputConfig


class PostProcessorConfig(BaseModel):
    enabled: bool
    levels: List[PostProcessorLevelConfig]


class TransformerConfig(BaseModel):
    enabled: bool
    name: str
    output: TransformerOutputConfig


class NetworkConfig(BaseModel):
    base_url: str
    headers: Dict[str, str]
    timeout: int
    verify_ssl: bool
    rate_limit_seconds: int
    max_retries: int


class ScrapeLevelConfig(BaseModel):
    name: str
    entry_path: Optional[str] = None
    link_pattern: Optional[re.Pattern] = None
    save_raw: bool


class CollectorOutputConfig(BaseModel):
    file_naming: CollectorFileNamingConfig
    store_raw_file: bool
    raw_file_ext: str
    output_dir: str


class CollectorFileNamingConfig(BaseModel):
    path_index_start: Optional[int] = None
    path_index_end: Optional[int] = None
    separator: str = Field(default='_')
    decode_url: bool


class ExtractorInputConfig(BaseModel):
    file_ext: str
    input_dir: str


class PostProcessorLevelConfig(BaseModel):
    name: PostProcessorEnum
    processor_name: str
    enabled: bool


class TransformerOutputConfig(BaseModel):
    file_ext: str
    output_dir: str
    validate_output: bool
