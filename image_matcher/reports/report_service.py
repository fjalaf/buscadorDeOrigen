import pandas as pd
from pathlib import Path
from typing import List

from image_matcher.logger import LoggerService
from image_matcher.models.image_metadata import ImageMetadata
from image_matcher.models.match_result import MatchResult

class ReportService:
    def __init__(self, logger: LoggerService, settings: dict):
        self.logger = logger
        self.output_folder = Path(settings['OUTPUT_FOLDER'])
        # Ensure output folder exists just in case
        self.output_folder.mkdir(parents=True, exist_ok=True)
        
    def generate_report(self, scraper_images: List[ImageMetadata], matches: List[MatchResult]) -> None:
        """
        Generates a comprehensive Excel report summarizing the matching outcomes.
        """
        match_dict = {match.scraper_image.path: match for match in matches}
        
        data = []
        for img in scraper_images:
            if img.path in match_dict:
                match = match_dict[img.path]
                data.append({
                    "Scraper_File": str(img.path.name),
                    "Scraper_Folder": str(img.path.parent.name),
                    "Resultado": "Match",
                    "Resolucion": f"{img.width}x{img.height}",
                    "Original_File": str(match.original_image.path.name),
                    "Original_Folder": str(match.original_image.path.parent.name),
                    "FAISS_Score": round(match.similarity_score, 4),
                    "pHash_Distance": match.phash_distance
                })
            else:
                data.append({
                    "Scraper_File": str(img.path.name),
                    "Scraper_Folder": str(img.path.parent.name),
                    "Resultado": "No Match",
                    "Resolucion": f"{img.width}x{img.height}",
                    "Original_File": "",
                    "Original_Folder": "",
                    "FAISS_Score": "",
                    "pHash_Distance": ""
                })
                
        df = pd.DataFrame(data)
        report_path = self.output_folder / "reporte_general.xlsx"
        
        try:
            df.to_excel(report_path, index=False)
            self.logger.log(f"Excel report generated successfully at: {report_path}")
        except Exception as e:
            self.logger.log(f"Failed to generate Excel report: {e}")
