import sys
from pathlib import Path
import typer
import toml
from typing import Dict, Any
from rich.console import Console

# Add the project root to sys.path so we can import 'image_matcher' reliably
# regardless of where the script is executed from.
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from image_matcher.services.configuration_service import ConfigurationService
from image_matcher.logger import LoggerService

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
        
    except Exception as e:
        console.print(f"[bold red]Initialization Error:[/bold red] {str(e)}")
        raise typer.Exit(code=1)

if __name__ == '__main__':
    typer.run(main)
