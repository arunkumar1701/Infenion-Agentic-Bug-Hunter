import logging
import sys
import os

def setup_logger(name="BugHunter", level=logging.INFO):
    """
    Setup a standardized logger for the application
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
        
    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    
    # File Handler (optional)
    try:
        os.makedirs("logs", exist_ok=True)
        file_handler = logging.FileHandler("logs/bug_hunter.log")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception:
        pass  # Ignore file logging errors
        
    return logger

# Global logger instance
logger = setup_logger()
