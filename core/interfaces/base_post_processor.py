from abc import ABC, abstractmethod
from typing import Any


class BasePostProcessor(ABC):

    @abstractmethod
    def process(self) -> Any:
        pass
