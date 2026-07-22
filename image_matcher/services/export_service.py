import shutil
from pathlib import Path
from typing import List
from rich.progress import track

from image_matcher.logger import LoggerService
from image_matcher.models.image_metadata import ImageMetadata
from image_matcher.models.match_result import MatchResult

class ExportService:
    def __init__(self, logger: LoggerService, settings: dict):
        self.logger = logger
        self.output_folder = Path(settings['OUTPUT_FOLDER'])
        self.scraper_folder = Path(settings['SCRAPER_FOLDER'])
        
        self.match_folder = self.output_folder / "match"
        self.no_match_folder = self.output_folder / "no_match"
        
        # Create directories if they don't exist
        self.match_folder.mkdir(parents=True, exist_ok=True)
        self.no_match_folder.mkdir(parents=True, exist_ok=True)
        
    def export_images(self, scraper_images: List[ImageMetadata], matches: List[MatchResult]) -> None:
        """
        Physically copies ORIGINAL images to 'match' directory, renaming them to the scraper's name.
        Copies the unmatched scraper images to 'no_match' directory.
        Preserves original folder structure.
        """
        match_dict = {match.scraper_image.path: match for match in matches}
        
        self.logger.log("Starting physical export of files...")
        
        for img in track(scraper_images, description="[yellow]Exporting files..."):
            try:
                # Find relative path from the scraper base folder
                try:
                    rel_path = img.path.relative_to(self.scraper_folder)
                except ValueError:
                    rel_path = Path(img.path.name)
                
                if img.path in match_dict:
                    match = match_dict[img.path]
                    original = match.original_image
                    
                    # Maintain folder structure
                    target_dir = self.match_folder / rel_path.parent
                    target_dir.mkdir(parents=True, exist_ok=True)
                    
                    # Name from scraper, extension from original
                    target_name = f"{img.path.stem}{original.path.suffix}"
                    target_path = target_dir / target_name
                    
                    if target_path.exists():
                        target_path = target_dir / f"{img.path.stem}_{original.size_bytes}{original.path.suffix}"
                        
                    # Copy the ORIGINAL image to get high quality
                    shutil.copy2(str(original.path), str(target_path))
                    
                else:
                    target_dir = self.no_match_folder / rel_path.parent
                    target_dir.mkdir(parents=True, exist_ok=True)
                    
                    target_path = target_dir / img.path.name
                    if target_path.exists():
                        target_path = target_dir / f"{img.path.stem}_{img.size_bytes}{img.path.suffix}"
                        
                    # Copy scraper image for unmatched files
                    shutil.copy2(str(img.path), str(target_path))
            except Exception as e:
                self.logger.log(f"Failed to export {img.path}: {e}")
                
        self.logger.log(f"Export completed. Files saved in {self.output_folder}")
