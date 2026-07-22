import sys
import os
from pathlib import Path
import typer
import toml
from typing import Dict, Any
from rich.console import Console

# Workaround for macOS OpenMP linking issues with FAISS, PyTorch and OpenCV
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

# Add the project root to sys.path so we can import 'image_matcher' reliably
# regardless of where the script is executed from.
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from image_matcher.services.configuration_service import ConfigurationService
from image_matcher.logger import LoggerService
from image_matcher.services.image_explorer import ImageExplorerService
from image_matcher.core.ai_engine import AIEngine
from image_matcher.services.embedding_service import EmbeddingService
from image_matcher.services.quality_service import QualityService
from image_matcher.services.duplicate_detector import DuplicateDetectorService
from image_matcher.services.matching_service import MatchingService
from image_matcher.services.cache_service import CacheService
from image_matcher.services.export_service import ExportService
from image_matcher.reports.report_service import ReportService

console = Console()

def load_settings(config_path: Path) -> Dict[str, Any]:
    if not config_path.exists():
        console.print(f"[red]Error:[/red] Configuration file not found at {config_path}")
        raise typer.Exit(code=1)
    
    with open(config_path, 'r') as config_file:
        settings = toml.load(config_file)
    return settings

def main():
    # Resolve the config path relative to the project root
    config_path = project_root / 'config' / 'settings.toml'
    
    try:
        settings = load_settings(config_path)
        logger_service = LoggerService(settings.get('LOG_LEVEL', 'INFO'))
        configuration_service = ConfigurationService(settings)
        
        # Validate settings and folders
        configuration_service.validate_settings()
        logger_service.log('Configuration loaded and settings validated successfully.')
        
        # Phase 2: Explore images
        explorer_service = ImageExplorerService(logger_service)
        
        original_folder = Path(settings['ORIGINAL_FOLDER'])
        scraper_folder = Path(settings['SCRAPER_FOLDER'])
        
        original_images = explorer_service.explore_directory(original_folder)
        scraper_images = explorer_service.explore_directory(scraper_folder)
        
        console.print(f"[bold green]Exploration Complete![/bold green]")
        console.print(f" - Originals: {len(original_images)}")
        console.print(f" - Scraper: {len(scraper_images)}")

        # Phase 3: AI and Embeddings with Caching Layer
        cache_service = CacheService(logger_service, settings)
        
        # Scraper caching logic
        cached_scraper = cache_service.load_images("scraper_images")
        if cached_scraper is not None:
            scraper_images = cached_scraper
        else:
            ai_engine = AIEngine(logger_service, use_mps=settings.get('USE_MPS', True))
            embedding_service = EmbeddingService(logger_service, ai_engine)
            embedding_service.process_images(scraper_images, description="Scraper")
            cache_service.save_images("scraper_images", scraper_images)
            
        # Originals caching logic
        cached_originals = cache_service.load_images("original_images")
        if cached_originals is not None:
            original_images = cached_originals
        else:
            if 'embedding_service' not in locals():
                ai_engine = AIEngine(logger_service, use_mps=settings.get('USE_MPS', True))
                embedding_service = EmbeddingService(logger_service, ai_engine)
            embedding_service.process_images(original_images, description="Originals")
            cache_service.save_images("original_images", original_images)
        
        # Phases 4 & 5: Duplicate Detection & Quality Score
        quality_service = QualityService()
        duplicate_detector = DuplicateDetectorService(logger_service, quality_service, settings)
        
        console.print("[cyan]Starting Duplicate Detection in Scraper images...[/cyan]")
        clean_scraper_images = duplicate_detector.detect_and_resolve_duplicates(scraper_images)
        
        console.print(f"[bold green]Duplicate Resolution Complete![/bold green]")
        console.print(f" - Scraper Images remaining: {len(clean_scraper_images)}")
        
        # Phase 6: Vector Search & Matching
        console.print("[cyan]Building FAISS Index and searching for matches...[/cyan]")
        matching_service = MatchingService(logger_service, quality_service, settings)
        matches = matching_service.build_and_search(original_images, clean_scraper_images)
        
        console.print(f"[bold green]Matching Phase Complete![/bold green]")
        console.print(f" - Total matches found: {len(matches)}")
        
        # Phases 7 & 8: Export and Reporting
        console.print("[cyan]Exporting results and generating Excel report...[/cyan]")
        export_service = ExportService(logger_service, settings)
        export_service.export_images(clean_scraper_images, matches)
        
        report_service = ReportService(logger_service, settings)
        report_service.generate_report(clean_scraper_images, matches)
        
        console.print("[bold green]All phases completed successfully! Check your Output folder.[/bold green]")
        
    except Exception as e:
        console.print(f"[bold red]Initialization Error:[/bold red] {str(e)}")
        raise typer.Exit(code=1)

if __name__ == '__main__':
    typer.run(main)
