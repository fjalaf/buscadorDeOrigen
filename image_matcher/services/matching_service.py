import faiss
import numpy as np
import imagehash
from typing import List
from rich.progress import track

from image_matcher.logger import LoggerService
from image_matcher.models.image_metadata import ImageMetadata
from image_matcher.models.match_result import MatchResult

class MatchingService:
    def __init__(self, logger: LoggerService, settings: dict):
        self.logger = logger
        self.similarity_threshold = settings.get('SIMILARITY_THRESHOLD', 0.9)
        self.phash_threshold = settings.get('PHASH_THRESHOLD', 10)
        
    def build_and_search(self, originals: List[ImageMetadata], scraper_imgs: List[ImageMetadata]) -> List[MatchResult]:
        """
        Builds a FAISS index from the originals' embeddings and searches for matches 
        using the scraper images. Performs secondary pHash validation.
        """
        valid_originals = [img for img in originals if img.embedding is not None]
        if not valid_originals:
            self.logger.log("No valid original embeddings found to build index.")
            return []
            
        # Determine dimension from the first embedding
        dimension = len(valid_originals[0].embedding)
        
        # Build FAISS Index (Inner Product for cosine similarity since vectors are normalized)
        index = faiss.IndexFlatIP(dimension)
        
        # Create embedding matrix (FAISS requires float32)
        embeddings_matrix = np.vstack([img.embedding for img in valid_originals]).astype('float32')
        index.add(embeddings_matrix)
        
        self.logger.log(f"FAISS index built with {index.ntotal} original images (dimension {dimension}).")
        
        matches = []
        # We query top 3 to be safe, in case the closest vector fails the pHash check but the 2nd passes.
        k = min(3, index.ntotal)
        
        for scraper_img in track(scraper_imgs, description="[magenta]Searching FAISS Index..."):
            if scraper_img.embedding is None:
                continue
                
            query = np.array([scraper_img.embedding]).astype('float32')
            distances, indices = index.search(query, k)
            
            for rank in range(k):
                score = distances[0][rank]
                
                # If score is below threshold, stop checking further neighbors as they are sorted descending
                if score < self.similarity_threshold:
                    break 
                    
                orig_idx = indices[0][rank]
                original_img = valid_originals[orig_idx]
                
                # Secondary validation: pHash difference
                scraper_hash = imagehash.hex_to_hash(scraper_img.phash) if scraper_img.phash else None
                original_hash = imagehash.hex_to_hash(original_img.phash) if original_img.phash else None
                
                if scraper_hash is not None and original_hash is not None:
                    phash_diff = scraper_hash - original_hash
                    
                    if phash_diff <= self.phash_threshold:
                        match = MatchResult(
                            scraper_image=scraper_img,
                            original_image=original_img,
                            similarity_score=float(score),
                            phash_distance=phash_diff
                        )
                        matches.append(match)
                        # We only need one reliable match per scraper image
                        break 
                        
        self.logger.log(f"Matching complete. Found {len(matches)} solid matches.")
        return matches
