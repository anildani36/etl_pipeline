from abc import ABC, abstractmethod
from typing import Iterable


from abc import ABC, abstractmethod
from typing import Iterable


class BaseCollector(ABC):
    """
    Abstract base class for all collector implementations.

    A Collector is responsible for retrieving raw source documents
    from external systems (e.g., HTTP endpoints, APIs, file systems)
    and returning references (paths or URLs) to the collected artifacts.

    Subclasses must implement the `collect()` method.

    Design Contract:
    ----------------
    - Should NOT perform extraction or transformation.
    - Should ONLY retrieve raw documents.
    - Should return an iterable of file paths or URLs.
    - Should raise domain-specific exceptions on failure.
    """

    @abstractmethod
    def collect(self) -> Iterable[str]:
        """
        Execute the collection process.

        Returns:
            Iterable[str]:
                A collection of identifiers representing
                collected artifacts. Typically:
                - File paths to downloaded files
                - URLs of remote resources
                - Object storage keys (S3, etc.)

        Raises:
            NetworkError:
                If remote resource fetching fails.
            PermissionError:
                If access is denied.
            PipelineError:
                For collector-specific failures.

        Notes:
            - This method should be idempotent if possible.
            - Implementation should handle retries and throttling.
            - Logging should be done at implementation level.
        """
        pass
