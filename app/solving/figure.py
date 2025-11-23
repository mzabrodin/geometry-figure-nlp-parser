from abc import abstractmethod, ABC
from typing import Optional

from app.extracting.extracted_info import ExtractedInfo


class FigureError(Exception):
    pass


class Figure(ABC):
    @abstractmethod
    def __init__(self, extracted_info: ExtractedInfo) -> None:
        self.extracted_info = extracted_info

    @abstractmethod
    def _calculate(self) -> None:
        pass

    @abstractmethod
    def _load_information(self) -> None:
        pass

    @abstractmethod
    def _calculate_answer(self) -> Optional[float | str]:
        pass

    @abstractmethod
    def get_answer(self) -> Optional[float | str]:
        pass

    @abstractmethod
    def __str__(self) -> str:
        pass
