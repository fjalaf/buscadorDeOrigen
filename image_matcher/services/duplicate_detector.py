import shutil
import os
import numpy as np
import imagehash
from pathlib import Path
from collections import defaultdict
from typing import List, Dict

from image_matcher.models.image_metadata import ImageMetadata
from image_matcher.logger import LoggerService
from image_matcher.services.quality_service import QualityService

class DuplicateDetectorService:
    def __init__(self, logger: LoggerService, quality_service: QualityService, settings: dict):
        self.logger = logger
        self.quality_service = quality_service
        self.phash_threshold = settings.get('PHASH_THRESHOLD', 10)
        self.similarity_threshold = settings.get('SIMILARITY_THRESHOLD', 0.9)
        self.output_folder = Path(settings['OUTPUT_FOLDER'])
        
    def detect_and_resolve_duplicates(self, scraper_images: List[ImageMetadata]) -> List[ImageMetadata]:
        """
        Groups images by their containing directory and evaluates them for duplicates.
        Retains only the best quality image among duplicates, moving the rest to output/duplicados.
        """
        groups: Dict[Path, List[ImageMetadata]] = defaultdict(list)
        for img in scraper_images:
            groups[img.path.parent].append(img)
            
        final_images = []
        total_duplicates_moved = 0
        
        for folder, images in groups.items():
            if len(images) > 1:
                resolved = self._resolve_group(images, folder)
                final_images.extend(resolved)
                total_duplicates_moved += (len(images) - len(resolved))
            else:
                final_images.extend(images)
            
        self.logger.log(f"Duplicate detection completed. Found and moved {total_duplicates_moved} duplicate images.")
        return final_images

    def _resolve_group(self, images: List[ImageMetadata], folder: Path) -> List[ImageMetadata]:
        # Calculate scores for all images in the group
        scored_images = [(img, self.quality_service.calculate_score(img)) for img in images]
        
        # Sort by score descending so the absolute best quality is evaluated first and becomes the "keeper"
        scored_images.sort(key=lambda x: x[1], reverse=True)
        
        kept_images = []
        discarded_images = []
        
        for img, score in scored_images:
            is_duplicate = False
            img_phash = imagehash.hex_to_hash(img.phash) if img.phash else None
            
            # Compare current image against all already kept images in this directory
            for kept, kept_score in kept_images:
                kept_phash = imagehash.hex_to_hash(kept.phash) if kept.phash else None
                
                # Check pHash difference
                if img_phash is not None and kept_phash is not None:
                    phash_diff = img_phash - kept_phash
                else:
                    phash_diff = float('inf')
                    
                # Check Embedding cosine similarity
                cos_sim = 0.0
                if img.embedding is not None and kept.embedding is not None:
                    # Both vectors are already normalized (from AI Engine)
                    cos_sim = np.dot(img.embedding, kept.embedding)
                    
                # The documentation states: "Si ambas técnicas indican duplicado -> calcular Quality Score"
                # Since we already sorted by quality score, if it's a duplicate, it loses.
                if phash_diff <= self.phash_threshold and cos_sim >= self.similarity_threshold:
                    is_duplicate = True
                    break
                    
            if is_duplicate:
                discarded_images.append(img)
            else:
                kept_images.append((img, score))
                
        # Move discarded images physically to output/duplicados/
        if discarded_images:
            # We append the original folder's parent structure if possible, but just the folder name 
            # is often sufficient as per Phase 5 docs ("output/duplicados/[nombre_carpeta]").
            target_dir = self.output_folder / "duplicados" / folder.name
            target_dir.mkdir(parents=True, exist_ok=True)
            
            for dup in discarded_images:
                target_path = target_dir / dup.path.name

                # Avoid silently overwriting an existing file, e.g. when two different scraper
                # subfolders share the same leaf folder name and a same-named discarded image.
                if target_path.exists():
                    target_path = target_dir / f"{dup.path.stem}_{dup.size_bytes}{dup.path.suffix}"

                try:
                    # Move the file
                    shutil.move(str(dup.path), str(target_path))
                    # Note: We do not modify original 'dup.path' in ImageMetadata because it's discarded anyway.
                except Exception as e:
                    self.logger.log(f"Warning: Failed to move duplicate {dup.path} -> {target_path}. {e}")
                    
        # Return only the images that survived
        return [kept for kept, _ in kept_images]
