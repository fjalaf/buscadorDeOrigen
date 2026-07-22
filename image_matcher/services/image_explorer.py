import os
from pathlib import Path
from datetime import datetime
from typing import List
from PIL import Image, UnidentifiedImageError

from image_matcher.models.image_metadata import ImageMetadata
from image_matcher.logger import LoggerService

class ImageExplorerService:
    def __init__(self, logger: LoggerService):
        self.logger = logger
        # Valid extensions could be checked, but Pillow handles format checking
        # so we primarily rely on whether Pillow can open it.
        self.ignored_files = {'.ds_store', 'thumbs.db'}
        
    def explore_directory(self, folder_path: Path) -> List[ImageMetadata]:
        """
        Recursively explores a directory looking for valid images.
        """
        if not folder_path.exists() or not folder_path.is_dir():
            self.logger.log(f"Warning: Directory {folder_path} does not exist or is not a directory.")
            return []

        images: List[ImageMetadata] = []
        
        self.logger.log(f"Scanning directory: {folder_path}")
        
        for root, dirs, files in os.walk(folder_path):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if d and not d.startswith('.')]
            
            for file_name in files:
                # Ignore explicitly ignored files and hidden files
                if file_name.startswith('.') or file_name.lower() in self.ignored_files:
                    continue
                
                file_path = Path(root) / file_name
                
                try:
                    # Attempt to open the image using Pillow to ensure it is valid
                    with Image.open(file_path) as img:
                        img.verify()  # Verifies that it is, in fact, an image (without decoding it completely)
                        
                        # We need to reopen because verify() closes/invalidates the file object sometimes,
                        # or at least prevents some attributes from being read easily depending on format.
                        # However, width and height are usually available before verify.
                        width, height = img.size
                        
                    # Extract file stats
                    stat = file_path.stat()
                    size_bytes = stat.st_size
                    modified_date = datetime.fromtimestamp(stat.st_mtime)
                    
                    metadata = ImageMetadata(
                        path=file_path,
                        name=file_path.stem,
                        extension=file_path.suffix.lower(),
                        width=width,
                        height=height,
                        size_bytes=size_bytes,
                        modified_date=modified_date
                    )
                    images.append(metadata)
                    
                except (UnidentifiedImageError, OSError, ValueError) as e:
                    # Not an image or corrupted file, simply ignore it
                    pass
                except Exception as e:
                    # Unexpected error, log it but don't crash
                    self.logger.log(f"Unexpected error reading {file_path}: {e}")

        self.logger.log(f"Found {len(images)} valid images in {folder_path}")
        return images
