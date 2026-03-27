import argparse
import logging
import sys
from pathlib import Path

import yaml

from models.pipeline_config import PipelineConfig
from pipeline import Pipeline
from post_processor import PostProcessor

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(name)s - %(funcName)s - %(message)s'
)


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
        logger.info("Exiting main program with exist code 1.")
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
        logger.info("Exiting main program with exist code 1.")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Failed to read config file: {e}")
        logger.info("Exiting main program with exist code 1.")
        sys.exit(1)

    # ----------------------------
    # Build pipeline config
    # ----------------------------
    try:
        logger.info("Loading config file to pydantic model ...")
        config = PipelineConfig(**yaml_config)
    except Exception as e:
        logger.exception(f"Invalid configuration structure: {e}")
        logger.info("Exiting main program with exist code 1.")
        sys.exit(1)

    # ----------------------------
    # Run pipeline
    # ----------------------------
    try:
        logger.info("Starting pipeline ...")
        pipeline = Pipeline(config)
        pipeline.run()
        logger.info("Pipeline completed successfully.")
        logger.info("Exiting main program with exist code 0.")
    except Exception as e:
        logger.exception(f"Pipeline execution failed: {e}")
        logger.info("Exiting main program with exist code 1.")
        sys.exit(1)


if __name__ == "__main__":
    main()
    # config_path = Path("configs/admin_code/v1/virginia.yaml")
    # logger.info(f"Reading configuration from {config_path}")
    # with config_path.open("r", encoding="utf-8") as f:
    #     yaml_config = yaml.safe_load(f)
    # config = PipelineConfig(**yaml_config)
    # post_processor = PostProcessor(config)
    # post_processor.process()