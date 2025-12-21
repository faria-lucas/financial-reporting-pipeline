# Abstract Ingestion Class
from abc import ABC, abstractmethod
from typing import List
from src.models.sale import Sale


class DataSource(ABC):
    def __init__(self, file_path: str):
        self.file_path = file_path

    @abstractmethod
    def extract(self) -> List[Sale]:
        """
        Reads raw data and returns a list of normalized Sale objects
        """
        pass

# print("This is a test.")