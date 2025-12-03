"""
Logging configuration for MODE project
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import paths

def setup_logging(name: str = "MODE",
                 log_level: str = "INFO",
                 log_to_file: bool = True,
                 log_to_console: bool = True,
                 log_dir: Optional[Path] = None) -> logging.Logger:
    """
    Setup logging configuration for MODE project
    
    Args:
        name: Logger name
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to log to file
        log_to_console: Whether to log to console
        log_dir: Directory for log files (default: results/logs)
    
    Returns:
        Configured logger instance
    """
    if log_dir is None:
        log_dir = paths.RESULTS_DIR / "logs"
    
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # File handler (detailed)
    if log_to_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"{name}_{timestamp}.log"
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)  # Log everything to file
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)
    
    # Console handler (simple)
    if log_to_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_handler.setFormatter(simple_formatter)
        logger.addHandler(console_handler)
    
    # Log startup message
    logger.info(f"Logging initialized for {name}")
    if log_to_file:
        logger.info(f"Log file: {log_file}")
    
    return logger

def get_logger(name: str = "MODE") -> logging.Logger:
    """
    Get or create logger with default configuration
    
    Args:
        name: Logger name
    
    Returns:
        Logger instance
    """
    logger = logging.getLogger(name)
    
    # If logger doesn't have handlers, setup default configuration
    if not logger.handlers:
        setup_logging(name)
    
    return logger

class LogMixin:
    """Mixin class to add logging capabilities to other classes"""
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for the class"""
        if not hasattr(self, '_logger'):
            class_name = self.__class__.__name__
            self._logger = get_logger(class_name)
        return self._logger
    
    def log_debug(self, message: str, *args, **kwargs):
        """Log debug message"""
        self.logger.debug(message, *args, **kwargs)
    
    def log_info(self, message: str, *args, **kwargs):
        """Log info message"""
        self.logger.info(message, *args, **kwargs)
    
    def log_warning(self, message: str, *args, **kwargs):
        """Log warning message"""
        self.logger.warning(message, *args, **kwargs)
    
    def log_error(self, message: str, *args, **kwargs):
        """Log error message"""
        self.logger.error(message, *args, **kwargs)
    
    def log_critical(self, message: str, *args, **kwargs):
        """Log critical message"""
        self.logger.critical(message, *args, **kwargs)
    
    def log_exception(self, message: str, *args, **kwargs):
        """Log exception with traceback"""
        self.logger.exception(message, *args, **kwargs)

def log_function_call(logger: Optional[logging.Logger] = None):
    """
    Decorator to log function calls
    
    Args:
        logger: Logger instance (default: create new)
    
    Returns:
        Decorated function
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Get logger
            if logger is None:
                func_logger = get_logger(func.__module__)
            else:
                func_logger = logger
            
            # Log function call
            func_logger.debug(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")
            
            try:
                result = func(*args, **kwargs)
                func_logger.debug(f"{func.__name__} returned: {result}")
                return result
            except Exception as e:
                func_logger.error(f"{func.__name__} raised {type(e).__name__}: {e}")
                raise
        
        return wrapper
    return decorator

def log_class_methods(cls):
    """
    Class decorator to add logging to all methods
    
    Args:
        cls: Class to decorate
    
    Returns:
        Decorated class
    """
    class DecoratedClass(cls):
        def __getattribute__(self, name):
            attr = super().__getattribute__(name)
            
            if callable(attr) and not name.startswith('_'):
                # Create logger for this class
                logger = get_logger(cls.__name__)
                
                # Wrap method with logging
                def logged_method(*args, **kwargs):
                    logger.debug(f"Calling {cls.__name__}.{name}")
                    try:
                        result = attr(*args, **kwargs)
                        logger.debug(f"{cls.__name__}.{name} completed successfully")
                        return result
                    except Exception as e:
                        logger.error(f"{cls.__name__}.{name} failed: {e}")
                        raise
                
                return logged_method
            
            return attr
    
    return DecoratedClass

def setup_performance_logging():
    """Setup performance logging for profiling"""
    import time
    from functools import wraps
    
    performance_logger = get_logger("PERFORMANCE")
    
    def performance_decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.perf_counter()
            result = func(*args, **kwargs)
            end_time = time.perf_counter()
            
            execution_time = end_time - start_time
            performance_logger.info(
                f"{func.__module__}.{func.__name__} executed in {execution_time:.4f} seconds"
            )
            
            return result
        return wrapper
    
    return performance_decorator

def log_to_dataframe(log_file: Path) -> "pd.DataFrame":
    """
    Parse log file and convert to DataFrame
    
    Args:
        log_file: Path to log file
    
    Returns:
        DataFrame with log entries
    """
    import pandas as pd
    import re
    
    log_entries = []
    pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) - ([^-]+) - ([^-]+) - ([^:]+):(\d+) - (.+)'
    
    with open(log_file, 'r') as f:
        for line in f:
            match = re.match(pattern, line.strip())
            if match:
                timestamp, logger_name, level, filename, lineno, message = match.groups()
                
                log_entries.append({
                    'timestamp': pd.to_datetime(timestamp),
                    'logger': logger_name,
                    'level': level,
                    'filename': filename,
                    'lineno': int(lineno),
                    'message': message
                })
    
    return pd.DataFrame(log_entries)

def analyze_logs(log_dir: Optional[Path] = None) -> Dict:
    """
    Analyze log files
    
    Args:
        log_dir: Directory containing log files
    
    Returns:
        Dictionary with log analysis
    """
    if log_dir is None:
        log_dir = paths.RESULTS_DIR / "logs"
    
    if not log_dir.exists():
        return {"error": "Log directory not found"}
    
    import pandas as pd
    from collections import Counter
    
    log_files = list(log_dir.glob("*.log"))
    
    if not log_files:
        return {"error": "No log files found"}
    
    all_entries = []
    for log_file in log_files:
        try:
            df = log_to_dataframe(log_file)
            df['log_file'] = log_file.name
            all_entries.append(df)
        except Exception as e:
            print(f"Error parsing {log_file}: {e}")
    
    if not all_entries:
        return {"error": "Could not parse any log files"}
    
    # Combine all entries
    combined_df = pd.concat(all_entries, ignore_index=True)
    
    # Analysis
    analysis = {
        'total_entries': len(combined_df),
        'log_files': len(log_files),
        'time_range': {
            'start': combined_df['timestamp'].min(),
            'end': combined_df['timestamp'].max()
        },
        'level_distribution': combined_df['level'].value_counts().to_dict(),
        'logger_distribution': combined_df['logger'].value_counts().head(10).to_dict(),
        'error_messages': combined_df[combined_df['level'] == 'ERROR']['message'].tolist()[:10],
        'warning_messages': combined_df[combined_df['level'] == 'WARNING']['message'].tolist()[:10]
    }
    
    # Most common messages
    message_counts = Counter(combined_df['message'])
    analysis['common_messages'] = dict(message_counts.most_common(10))
    
    return analysis

def main():
    """Test logging configuration"""
    print("Testing logging configuration...")
    
    # Setup logging
    logger = setup_logging("TEST", log_level="DEBUG")
    
    # Test different log levels
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    logger.critical("Critical message")
    
    # Test LogMixin
    class TestClass(LogMixin):
        def test_method(self):
            self.log_info("Testing LogMixin")
            try:
                raise ValueError("Test exception")
            except:
                self.log_exception("Exception occurred")
    
    test_obj = TestClass()
    test_obj.test_method()
    
    # Test function decorator
    @log_function_call()
    def test_function(x, y):
        return x + y
    
    result = test_function(2, 3)
    print(f"Test function result: {result}")
    
    print("✅ Logging tests completed!")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())