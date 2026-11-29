from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class BaseVisionProvider(ABC):
    @abstractmethod
    def analyze_image(self, image_path: Path, prompt: str) -> Any:
        raise NotImplementedError
