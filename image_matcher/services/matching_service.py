import faiss
import numpy as np
import imagehash
from typing import List
from rich.progress import track

from image_matcher.logger import LoggerService
from image_matcher.models.image_metadata import ImageMetadata
from image_matcher.models.match_result import MatchResult
from image_matcher.services.quality_service import QualityService

class MatchingService:
    def __init__(self, logger: LoggerService, quality_service: QualityService, settings: dict):
        self.logger = logger
        self.quality_service = quality_service
        self.similarity_threshold = settings.get('SIMILARITY_THRESHOLD', 0.9)
        self.phash_threshold = settings.get('PHASH_THRESHOLD', 10)
        self.quality_tiebreak_epsilon = settings.get('QUALITY_TIEBREAK_EPSILON', 0.02)
        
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
        # We query top 5 to have enough candidates when the Originals folder contains
        # multiple resolution/quality variants of the same photo (Module 4 never dedupes
        # Originals, so those variants can all land in the index).
        k = min(5, index.ntotal)

        for scraper_img in track(scraper_imgs, description="[magenta]Searching FAISS Index..."):
            if scraper_img.embedding is None:
                continue

            query = np.array([scraper_img.embedding]).astype('float32')
            distances, indices = index.search(query, k)

            scraper_hash = imagehash.hex_to_hash(scraper_img.phash) if scraper_img.phash else None

            # Collect every candidate that passes both the similarity and pHash checks,
            # instead of stopping at the first one FAISS ranks highest.
            candidates = []
            for rank in range(k):
                score = distances[0][rank]

                # Results are sorted descending, so once we drop below threshold we're done.
                if score < self.similarity_threshold:
                    break

                orig_idx = indices[0][rank]
                original_img = valid_originals[orig_idx]

                original_hash = imagehash.hex_to_hash(original_img.phash) if original_img.phash else None
                if scraper_hash is None or original_hash is None:
                    continue

                phash_diff = scraper_hash - original_hash
                if phash_diff <= self.phash_threshold:
                    candidates.append((original_img, float(score), phash_diff))

            if not candidates:
                continue

            # Raw FAISS winner (highest cosine similarity).
            best_score = candidates[0][1]

            # Among candidates whose similarity is within epsilon of the best one, they are
            # effectively tied matches for the same photo (e.g. a compressed duplicate sitting
            # alongside the full-resolution master in Originals) — prefer the highest quality one
            # instead of blindly trusting FAISS's raw ranking.
            tied = [c for c in candidates if best_score - c[1] <= self.quality_tiebreak_epsilon]
            original_img, score, phash_diff = max(
                tied, key=lambda c: self.quality_service.calculate_score(c[0])
            )

            matches.append(MatchResult(
                scraper_image=scraper_img,
                original_image=original_img,
                similarity_score=score,
                phash_distance=phash_diff
            ))

        self.logger.log(f"Matching complete. Found {len(matches)} solid matches.")
        return matches
