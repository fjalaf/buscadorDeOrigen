import os
import logging
import torch
from typing import Dict, Any

class ConfigurationService:
    def __init__(self, settings: Dict[str, Any]):
        self.settings = settings

    def validate_settings(self) -> None:
        required_keys = ['ORIGINAL_FOLDER', 'SCRAPER_FOLDER', 'OUTPUT_FOLDER', 'CACHE_FOLDER', 'SIMILARITY_THRESHOLD', 'PHASH_THRESHOLD', 'USE_MPS', 'MAX_WORKERS', 'LOG_LEVEL']
        for key in required_keys:
            if key not in self.settings:
                raise ValueError(f'Missing configuration setting: {key}')
            if isinstance(self.settings[key], str) and not self.settings[key].strip():
                raise ValueError(f'Configuration setting {key} cannot be empty.')

        # Input folders must exist and be readable
        input_folders = [self.settings['ORIGINAL_FOLDER'], self.settings['SCRAPER_FOLDER']]
        for folder in input_folders:
            if not os.path.exists(folder):
                raise FileNotFoundError(f'Missing input directory: {folder}')
            if not os.access(folder, os.R_OK):
                raise PermissionError(f'Permission denied for reading directory: {folder}')

        # Output folders should be created if they don't exist
        output_folders = [self.settings['OUTPUT_FOLDER'], self.settings['CACHE_FOLDER']]
        for folder in output_folders:
            if not os.path.exists(folder):
                os.makedirs(folder, exist_ok=True)
                logging.info(f'Created directory: {folder}')
            if not os.access(folder, os.W_OK):
                raise PermissionError(f'Permission denied for writing to directory: {folder}')

        if self.settings.get('USE_MPS') and not torch.backends.mps.is_available():
            logging.warning('MPS is not available. Falling back to CPU.')