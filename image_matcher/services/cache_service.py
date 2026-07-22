import pickle
from pathlib import Path
from typing import List, Optional
from image_matcher.logger import LoggerService
from image_matcher.models.image_metadata import ImageMetadata

class CacheService:
    def __init__(self, logger: LoggerService, settings: dict):
        self.logger = logger
        # We ensure the Cache folder defined in settings exists
        self.cache_folder = Path(settings.get('CACHE_FOLDER', './Cache'))
        self.cache_folder.mkdir(parents=True, exist_ok=True)
        
    def load_images(self, cache_name: str) -> Optional[List[ImageMetadata]]:
        """Loads a list of ImageMetadata from a pickle cache file if it exists."""
        cache_file = self.cache_folder / f"{cache_name}.pkl"
        if cache_file.exists():
            try:
                self.logger.log(f"Loading {cache_name} from cache (skipping heavy processing)...")
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                self.logger.log(f"Warning: Failed to load cache {cache_name}. Generating from scratch. Error: {e}")
        return None
        
    def save_images(self, cache_name: str, images: List[ImageMetadata]) -> None:
        """Saves a list of ImageMetadata to a pickle cache file."""
        cache_file = self.cache_folder / f"{cache_name}.pkl"
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(images, f)
            self.logger.log(f"Saved {cache_name} to cache successfully.")
        except Exception as e:
            self.logger.log(f"Warning: Failed to save cache {cache_name}. {e}")
