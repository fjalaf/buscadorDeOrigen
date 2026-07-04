# configuration_service.py

def load_configuration(file_path):
    import toml
    with open(file_path, 'r') as file:
        config = toml.load(file)
    return config

def validate_configuration(config):
    required_keys = ['ORIGINAL_FOLDER', 'SCRAPER_FOLDER', 'OUTPUT_FOLDER', 'CACHE_FOLDER',
                   'SIMILARITY_THRESHOLD', 'PHASH_THRESHOLD', 'USE_MPS', 'MAX_WORKERS', 'LOG_LEVEL']
    for key in required_keys:
        if key not in config:
            raise ValueError(f'Missing configuration key: {key}')
    return True

def setup_logger(config):
    import logging
    level = getattr(logging, config['LOG_LEVEL'].upper(), None)
    if not isinstance(level, int):
        raise ValueError(f'Invalid log level: {config['LOG_LEVEL']}')
    logging.basicConfig(level=level)
