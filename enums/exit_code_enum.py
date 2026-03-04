from enum import IntEnum


class ExitCode(IntEnum):
    """
    Pipeline Exit Codes

    0   SUCCESS
    10  CONFIG_NOT_FOUND
    11  CONFIG_INVALID_YAML
    12  CONFIG_SCHEMA_INVALID
    20  NETWORK_FAILURE
    30  EXTRACTION_FAILURE
    40  TRANSFORMATION_FAILURE
    50  PERSISTENCE_FAILURE
    99  UNKNOWN_ERROR

    10-19 Configuration Errors
    20-29 Collector Errors
    30-39 Extractor Errors
    40-49 Transformer Errors
    50-59 Xml Errors
    """

    SUCCESS = 0

    # Configuration Errors
    CONFIG_NOT_FOUND = 10
    CONFIG_INVALID_YAML = 11
    CONFIG_SCHEMA_INVALID = 12

    # Collector Errors
    NETWORK_FAILURE = 20

    # Extractor Errors
    EXTRACTION_FAILURE = 30

    # Transformer Errors
    TRANSFORMATION_FAILURE = 40

    # Loader Errors
    PERSISTENCE_FAILURE = 50

    # Catch-all
    UNKNOWN_ERROR = 99