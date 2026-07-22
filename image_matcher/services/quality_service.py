import cv2
import numpy as np
from PIL import Image
from image_matcher.models.image_metadata import ImageMetadata

class QualityService:
    def calculate_score(self, img_meta: ImageMetadata) -> float:
        """
        Calculates a quality score based on Resolution + File Size + Sharpness.
        A higher score means better quality.
        """
        resolution_score = img_meta.width * img_meta.height
        size_score = img_meta.size_bytes
        
        try:
            with Image.open(img_meta.path) as img:
                img_gray = img.convert("L")
                image_cv = np.array(img_gray)
                sharpness = cv2.Laplacian(image_cv, cv2.CV_64F).var()
        except Exception:
            sharpness = 0.0
            
        # Give sharpness a high multiplier as it's a great tie-breaker for similar sizes/resolutions
        return resolution_score + (size_score * 0.1) + (sharpness * 100)
