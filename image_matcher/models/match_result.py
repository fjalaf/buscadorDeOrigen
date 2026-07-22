from dataclasses import dataclass
from image_matcher.models.image_metadata import ImageMetadata

@dataclass
class MatchResult:
    """
    Data model representing a verified match between a scraper image and an original image.
    """
    scraper_image: ImageMetadata
    original_image: ImageMetadata
    similarity_score: float
    phash_distance: int
