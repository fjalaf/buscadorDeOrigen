import imagehash
from PIL import Image
from typing import List
from rich.progress import track

from image_matcher.logger import LoggerService
from image_matcher.models.image_metadata import ImageMetadata
from image_matcher.core.ai_engine import AIEngine

class EmbeddingService:
    def __init__(self, logger: LoggerService, ai_engine: AIEngine):
        self.logger = logger
        self.ai_engine = ai_engine

    def process_images(self, images: List[ImageMetadata], description: str = "Processing") -> None:
        """
        Iterates over a list of ImageMetadata, calculating and storing their pHash
        and OpenCLIP embeddings. Skips images that already have embeddings.
        """
        # Filter images that actually need processing
        to_process = [img for img in images if img.embedding is None or img.phash is None]
        
        if not to_process:
            self.logger.log(f"All images in {description} are already processed.")
            return

        self.logger.log(f"Starting embedding generation for {len(to_process)} images ({description})...")

        for img_meta in track(to_process, description=f"[cyan]Generating Embeddings ({description})..."):
            try:
                # Open image
                with Image.open(img_meta.path) as img:
                    # Convert to RGB as many models (and pHash) expect a standardized format,
                    # avoiding issues with RGBA or grayscale images
                    img_rgb = img.convert("RGB")
                    
                    # 1. Calculate pHash
                    if img_meta.phash is None:
                        img_meta.phash = str(imagehash.phash(img_rgb))
                    
                    # 2. Calculate OpenCLIP Embedding
                    if img_meta.embedding is None:
                        img_meta.embedding = self.ai_engine.encode_image(img_rgb)
                        
            except Exception as e:
                self.logger.log(f"Error generating embedding for {img_meta.path}: {e}")

        self.logger.log(f"Completed processing for {description}.")
