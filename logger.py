"""
Logging configuration for college scraper
Provides console and file logging with progress tracking
"""
import logging
import os
from datetime import datetime


class ScraperLogger:
    """Manages logging for the scraper application"""
    
    def __init__(self, log_dir='logs'):
        """
        Initialize logger with file and console handlers
        
        Args:
            log_dir: Directory to store log files
        """
        self.log_dir = log_dir
        self.logger = logging.getLogger('CollegeScraper')
        self.logger.setLevel(logging.DEBUG)
        
        # Prevent duplicate handlers if logger already exists
        if self.logger.handlers:
            return
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        simple_formatter = logging.Formatter(
            '%(levelname)s: %(message)s'
        )
        
        # File handler - detailed logs
        log_filename = os.path.join(
            log_dir,
            f'scraper_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
        )
        file_handler = logging.FileHandler(log_filename, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        
        # Console handler - important messages only
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(simple_formatter)
        
        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        self.logger.info(f"Logger initialized. Log file: {log_filename}")
    
    def get_logger(self):
        """Return the configured logger instance"""
        return self.logger
    
    def log_progress(self, current, total, message=""):
        """
        Log progress with percentage
        
        Args:
            current: Current count
            total: Total count
            message: Optional message to include
        """
        percentage = (current / total * 100) if total > 0 else 0
        progress_msg = f"Progress: {current}/{total} ({percentage:.1f}%)"
        if message:
            progress_msg += f" - {message}"
        self.logger.info(progress_msg)
    
    def log_error_with_context(self, error, context=""):
        """
        Log error with additional context
        
        Args:
            error: Exception or error message
            context: Additional context about where error occurred
        """
        error_msg = f"Error: {str(error)}"
        if context:
            error_msg = f"{context} - {error_msg}"
        self.logger.error(error_msg, exc_info=True)
    
    def log_summary(self, stats):
        """
        Log summary statistics
        
        Args:
            stats: Dictionary containing scraping statistics
        """
        self.logger.info("="*50)
        self.logger.info("SCRAPING SUMMARY")
        self.logger.info("="*50)
        for key, value in stats.items():
            self.logger.info(f"{key}: {value}")
        self.logger.info("="*50)


# Global logger instance
_logger_instance = None


def get_logger():
    """Get or create the global logger instance"""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = ScraperLogger()
    return _logger_instance.get_logger()


def init_logger(log_dir='logs'):
    """
    Initialize the global logger
    
    Args:
        log_dir: Directory to store log files
    """
    global _logger_instance
    _logger_instance = ScraperLogger(log_dir)
    return _logger_instance.get_logger()
