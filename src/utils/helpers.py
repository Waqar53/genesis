"""
GENESIS Helper Functions
Utility decorators and functions for the system
"""

import time
import random
import functools
from typing import Callable, Any, Optional
from loguru import logger


def retry(max_attempts: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """
    Retry decorator with exponential backoff
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries (seconds)
        backoff: Multiplier for delay after each attempt
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_attempts}): {e}"
                        )
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_attempts} attempts: {e}"
                        )
                        
            raise last_exception
            
        return wrapper
    return decorator


def timing(func: Callable) -> Callable:
    """Decorator to measure function execution time"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start = time.time()
        result = func(*args, **kwargs)
        duration = time.time() - start
        logger.debug(f"{func.__name__} took {duration:.3f}s")
        return result
    return wrapper


def human_delay(min_delay: float = 0.1, max_delay: float = 0.5):
    """
    Add human-like random delay
    
    Args:
        min_delay: Minimum delay in seconds
        max_delay: Maximum delay in seconds
    """
    delay = random.uniform(min_delay, max_delay)
    time.sleep(delay)


def safe_execute(func: Callable, *args, default=None, **kwargs) -> Any:
    """
    Safely execute a function, return default on error
    
    Args:
        func: Function to execute
        default: Value to return on error
        *args, **kwargs: Arguments to pass to function
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.error(f"Error in {func.__name__}: {e}")
        return default


class RateLimiter:
    """Simple rate limiter for API calls"""
    
    def __init__(self, max_calls: int, period: float):
        """
        Args:
            max_calls: Maximum number of calls
            period: Time period in seconds
        """
        self.max_calls = max_calls
        self.period = period
        self.calls = []
        
    def __call__(self, func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            
            # Remove old calls
            self.calls = [call for call in self.calls if call > now - self.period]
            
            if len(self.calls) >= self.max_calls:
                sleep_time = self.period - (now - self.calls[0])
                logger.warning(f"Rate limit reached, sleeping for {sleep_time:.2f}s")
                time.sleep(sleep_time)
                self.calls = []
                
            self.calls.append(time.time())
            return func(*args, **kwargs)
            
        return wrapper


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection"""
    if not text:
        return ""
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '&', '"', "'", ';', '|', '`', '$', '(', ')']
    for char in dangerous_chars:
        text = text.replace(char, '')
    return text.strip()


def get_platform() -> str:
    """Get the current platform"""
    import platform
    system = platform.system().lower()
    if system == "darwin":
        return "macos"
    return system
