"""
GENESIS Logger
Custom logging with Loguru for beautiful output and file rotation
"""

import sys
from pathlib import Path
from loguru import logger


class JarvisLogger:
    """Custom logger for GENESIS"""
    
    def __init__(self, log_dir: str = "./logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Remove default handler
        logger.remove()
        
        # Console handler (colored, readable)
        logger.add(
            sys.stdout,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> | <level>{message}</level>",
            level="INFO",
            colorize=True
        )
        
        # File handler (all logs)
        logger.add(
            self.log_dir / "genesis_{time:YYYY-MM-DD}.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            level="DEBUG",
            rotation="00:00",
            retention="7 days",
            compression="zip"
        )
        
        # Error file (errors only)
        logger.add(
            self.log_dir / "errors_{time:YYYY-MM-DD}.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            level="ERROR",
            rotation="00:00",
            retention="30 days"
        )
        
    def get_logger(self):
        return logger


# Global logger instance
jarvis_logger = JarvisLogger()
log = jarvis_logger.get_logger()
