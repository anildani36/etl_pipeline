from abc import ABC, abstractmethod

from models import OutputData


class BaseTransformer(ABC):
    @abstractmethod
    def transform(self, extracted_data: list[OutputData]):
        """
            Transforms the extracted data from pydantic model to xml_tools tree and
            writes it to local storage as xml_tools file

            Args:
                extracted_data (list[OutputData]): list of extracted data by extractor in pydantic model format

            Returns:
                None
        """
        pass
