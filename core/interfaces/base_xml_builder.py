from abc import ABC, abstractmethod


class BaseXmlBuilder(ABC):
    @abstractmethod
    def build(self, document):
        pass
