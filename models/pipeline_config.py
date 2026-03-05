import os
import re
from decimal import Decimal
from typing import Dict, Optional, Literal, Annotated

from pydantic import BaseModel, model_validator, Field

Version = Annotated[Decimal, Field(max_digits=5, decimal_places=2)]


class PipelineConfig(BaseModel):
    project: ProjectMetadata
    collector: CollectorConfig
    extractor: ExtractorConfig
    transformer: TransformerConfig
    xsd_path: str
    logging: LoggingConfig
    error_handling: ErrorHandlingConfig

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
    name: str
    network: NetworkConfig
    scrape_levels: list[ScrapeLevelConfig]
    output: CollectorOutputConfig


class ExtractorConfig(BaseModel):
    name: str
    input: ExtractorInputConfig


class TransformerConfig(BaseModel):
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
    store_raw_file: bool
    raw_file_ext: str
    output_dir: str


class ExtractorInputConfig(BaseModel):
    file_ext: str
    input_dir: str


class TransformerOutputConfig(BaseModel):
    file_ext: str
    output_dir: str
    validate_output: bool


class LoggingConfig(BaseModel):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    file: str


class ErrorHandlingConfig(BaseModel):
    continue_on_error: bool
    retry_failed: bool
    max_failures: int
