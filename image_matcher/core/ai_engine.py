import torch
import open_clip
from PIL import Image
import numpy as np
from typing import Tuple

from image_matcher.logger import LoggerService

class AIEngine:
    def __init__(self, logger: LoggerService, use_mps: bool = True):
        self.logger = logger
        self.device = self._get_device(use_mps)
        self.model_name = "ViT-B-32"
        self.pretrained = "laion2b_s34b_b79k"
        
        self.logger.log(f"Initializing AIEngine using device: {self.device}")
        
        # Load the model and preprocessing transforms
        model, _, preprocess = open_clip.create_model_and_transforms(
            self.model_name, 
            pretrained=self.pretrained
        )
        self.model = model.to(self.device)
        self.model.eval()  # Set to evaluation mode
        self.preprocess = preprocess
        
        self.logger.log("OpenCLIP model loaded successfully.")

    def _get_device(self, use_mps: bool) -> torch.device:
        if use_mps and torch.backends.mps.is_available():
            return torch.device("mps")
        return torch.device("cpu")

    def encode_image(self, image: Image.Image) -> np.ndarray:
        """
        Takes a PIL image and returns a normalized embedding vector as a numpy array.
        """
        # Preprocess and add batch dimension
        image_input = self.preprocess(image).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            image_features = self.model.encode_image(image_input)
            # Normalize the features
            image_features /= image_features.norm(dim=-1, keepdim=True)
            
        # Move to CPU and convert to numpy array
        return image_features.cpu().numpy().flatten()
