class LoggerService:
    def __init__(self, log_level: str):
        self.log_level = log_level

    def log(self, message: str):
        # A basic implementation. Later can be replaced by rich/loguru
        print(f"[{self.log_level}] {message}")
