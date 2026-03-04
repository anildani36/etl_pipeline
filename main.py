import argparse
import logging
import sys
from pathlib import Path

import yaml

from models.pipeline_config import PipelineConfig
from pipeline import Pipeline

logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run statutory data pipeline",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Example:
  python main.py --config configs/admin_code/v1/kentucky.yaml

Config file must be a valid YAML PipelineConfig.
        """
    )

    parser.add_argument(
        "--config",
        required=True,
        help="Path to YAML configuration file"
    )

    args = parser.parse_args()

    config_path = Path(args.config)

    # ----------------------------
    # Validate config path
    # ----------------------------
    if not config_path.exists():
        logger.error(f"Config file not found: {config_path}")
        logger.error("Example usage:")
        logger.error("python main.py --config configs/admin_code/v1/kentucky.yaml")
        sys.exit(1)

    # ----------------------------
    # Load YAML safely
    # ----------------------------
    try:
        logger.info(f"Reading configuration from {config_path}")
        with config_path.open("r", encoding="utf-8") as f:
            yaml_config = yaml.safe_load(f)
    except yaml.YAMLError as e:
        logger.exception(f"YAML parsing error in {config_path}: {e}")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Failed to read config file: {e}")
        sys.exit(1)

    # ----------------------------
    # Build pipeline config
    # ----------------------------
    try:
        logger.info(f"Loading config file to model: {config_path}")
        config = PipelineConfig(**yaml_config)
    except Exception as e:
        logger.exception(f"Invalid configuration structure: {e}")
        sys.exit(1)

    # ----------------------------
    # Run pipeline
    # ----------------------------
    try:
        logger.info(f"Starting pipeline {config.project.name}: version {config.project.version}")
        pipeline = Pipeline(config)
        pipeline.run()
        logger.info("Pipeline completed successfully.")
    except Exception as e:
        logger.exception(f"Pipeline execution failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
