from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

@dataclass
class ImageMetadata:
    """
    Data model for storing image information.
    """
    path: Path
    name: str
    extension: str
    width: int
    height: int
    size_bytes: int
    modified_date: datetime
    embedding: object = None # np.ndarray, using object for typing simplicity
    phash: str = None
