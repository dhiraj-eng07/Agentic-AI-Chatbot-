"""
Helper functions for AI Productivity Hub
"""
import hashlib
import uuid
import json
import re
import logging
from datetime import datetime, date, timedelta
from typing import Any, Dict, List, Optional, Union, Callable
from decimal import Decimal
import random
import string
import asyncio
import time
from functools import wraps
import inspect
import csv
import io

logger = logging.getLogger(__name__)

def generate_id(prefix: str = "") -> str:
    """
    Generate a unique ID
    """
    unique_id = str(uuid.uuid4()).replace("-", "")
    if prefix:
        return f"{prefix}_{unique_id}"
    return unique_id

def generate_short_id(length: int = 8) -> str:
    """
    Generate a short unique ID
    """
    chars = string.ascii_lowercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def hash_string(value: str, algorithm: str = "sha256") -> str:
    """
    Hash a string
    """
    hash_func = hashlib.new(algorithm)
    hash_func.update(value.encode('utf-8'))
    return hash_func.hexdigest()

def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """
    Safely load JSON string
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default

def safe_json_dumps(obj: Any, default: Callable = None) -> str:
    """
    Safely dump object to JSON string
    """
    if default is None:
        default = json_serializer
    
    try:
        return json.dumps(obj, default=default, ensure_ascii=False)
    except (TypeError, ValueError):
        return json.dumps({"error": "Could not serialize object"})

def json_serializer(obj: Any) -> Any:
    """
    JSON serializer for objects not serializable by default
    """
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    elif isinstance(obj, timedelta):
        return str(obj)
    elif isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, set):
        return list(obj)
    elif hasattr(obj, '__dict__'):
        return obj.__dict__
    elif hasattr(obj, 'to_dict'):
        return obj.to_dict()
    else:
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format datetime to string
    """
    if dt is None:
        return ""
    return dt.strftime(format_str)

def parse_datetime(dt_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> Optional[datetime]:
    """
    Parse string to datetime
    """
    try:
        return datetime.strptime(dt_str, format_str)
    except (ValueError, TypeError):
        return None

def get_time_ago(dt: datetime) -> str:
    """
    Get human-readable time ago string
    """
    now = datetime.utcnow()
    diff = now - dt
    
    if diff.days > 365:
        years = diff.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif diff.days > 30:
        months = diff.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "just now"

def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to max length
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def sanitize_html(text: str) -> str:
    """
    Sanitize HTML content
    """
    # Remove script tags
    text = re.sub(r'<script.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove other potentially dangerous tags
    dangerous_tags = ['onclick', 'onload', 'onerror', 'javascript:', 'vbscript:']
    for tag in dangerous_tags:
        text = re.sub(tag, '', text, flags=re.IGNORECASE)
    
    return text

def extract_emails(text: str) -> List[str]:
    """
    Extract email addresses from text
    """
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    return re.findall(email_pattern, text)

def extract_urls(text: str) -> List[str]:
    """
    Extract URLs from text
    """
    url_pattern = r'https?://[^\s]+'
    return re.findall(url_pattern, text)

def extract_hashtags(text: str) -> List[str]:
    """
    Extract hashtags from text
    """
    hashtag_pattern = r'#(\w+)'
    return re.findall(hashtag_pattern, text)

def extract_mentions(text: str) -> List[str]:
    """
    Extract mentions from text
    """
    mention_pattern = r'@(\w+)'
    return re.findall(mention_pattern, text)

def camel_to_snake(name: str) -> str:
    """
    Convert camelCase to snake_case
    """
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

def snake_to_camel(name: str) -> str:
    """
    Convert snake_case to camelCase
    """
    components = name.split('_')
    return components[0] + ''.join(x.title() for x in components[1:])

def dict_to_camel_case(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert dictionary keys from snake_case to camelCase
    """
    if not isinstance(data, dict):
        return data
    
    result = {}
    for key, value in data.items():
        if isinstance(value, dict):
            value = dict_to_camel_case(value)
        elif isinstance(value, list):
            value = [dict_to_camel_case(item) if isinstance(item, dict) else item for item in value]
        
        result[snake_to_camel(key)] = value
    
    return result

def dict_to_snake_case(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert dictionary keys from camelCase to snake_case
    """
    if not isinstance(data, dict):
        return data
    
    result = {}
    for key, value in data.items():
        if isinstance(value, dict):
            value = dict_to_snake_case(value)
        elif isinstance(value, list):
            value = [dict_to_snake_case(item) if isinstance(item, dict) else item for item in value]
        
        result[camel_to_snake(key)] = value
    
    return result

def flatten_dict(d: Dict[str, Any], parent_key: str = '', sep: str = '.') -> Dict[str, Any]:
    """
    Flatten a nested dictionary
    """
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)

def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    Split list into chunks of specified size
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

def remove_none_values(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Remove None values from dictionary
    """
    return {k: v for k, v in data.items() if v is not None}

def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge multiple dictionaries
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result

def deep_merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deep merge two dictionaries
    """
    result = dict1.copy()
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge_dicts(result[key], value)
        else:
            result[key] = value
    return result

def retry_on_exception(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """
    Decorator for retrying function on exception
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt == max_attempts - 1:
                        break
                    
                    logger.warning(
                        f"Attempt {attempt + 1} failed for {func.__name__}: {str(e)}. "
                        f"Retrying in {current_delay} seconds..."
                    )
                    
                    await asyncio.sleep(current_delay)
                    current_delay *= backoff
            
            logger.error(
                f"All {max_attempts} attempts failed for {func.__name__}: {str(last_exception)}"
            )
            raise last_exception
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt == max_attempts - 1:
                        break
                    
                    logger.warning(
                        f"Attempt {attempt + 1} failed for {func.__name__}: {str(e)}. "
                        f"Retrying in {current_delay} seconds..."
                    )
                    
                    time.sleep(current_delay)
                    current_delay *= backoff
            
            logger.error(
                f"All {max_attempts} attempts failed for {func.__name__}: {str(last_exception)}"
            )
            raise last_exception
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def timeout(seconds: float):
    """
    Decorator for adding timeout to function
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await asyncio.wait_for(func(*args, **kwargs), timeout=seconds)
            except asyncio.TimeoutError:
                logger.error(f"Function {func.__name__} timed out after {seconds} seconds")
                raise TimeoutError(f"Function {func.__name__} timed out")
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            # For sync functions, we need a different approach
            # This is a simple implementation that may not work in all cases
            start_time = time.time()
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time
            
            if elapsed > seconds:
                logger.error(f"Function {func.__name__} took {elapsed} seconds, exceeding timeout of {seconds}")
                raise TimeoutError(f"Function {func.__name__} timed out")
            
            return result
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def memoize(ttl: Optional[float] = None, maxsize: Optional[int] = 128):
    """
    Decorator for memoizing function results
    """
    def decorator(func):
        cache = {}
        
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            key = (args, tuple(sorted(kwargs.items())))
            
            if key in cache:
                result, timestamp = cache[key]
                if ttl is None or time.time() - timestamp < ttl:
                    return result
            
            result = await func(*args, **kwargs)
            cache[key] = (result, time.time())
            
            # Limit cache size
            if maxsize and len(cache) > maxsize:
                # Remove oldest entry
                oldest_key = min(cache.keys(), key=lambda k: cache[k][1])
                del cache[oldest_key]
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            key = (args, tuple(sorted(kwargs.items())))
            
            if key in cache:
                result, timestamp = cache[key]
                if ttl is None or time.time() - timestamp < ttl:
                    return result
            
            result = func(*args, **kwargs)
            cache[key] = (result, time.time())
            
            # Limit cache size
            if maxsize and len(cache) > maxsize:
                # Remove oldest entry
                oldest_key = min(cache.keys(), key=lambda k: cache[k][1])
                del cache[oldest_key]
            
            return result
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def csv_to_dict(csv_string: str) -> List[Dict[str, str]]:
    """
    Convert CSV string to list of dictionaries
    """
    reader = csv.DictReader(io.StringIO(csv_string))
    return list(reader)

def dict_to_csv(data: List[Dict[str, Any]]) -> str:
    """
    Convert list of dictionaries to CSV string
    """
    if not data:
        return ""
    
    output = io.StringIO()
    fieldnames = data[0].keys()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue()

def format_bytes(size: float) -> str:
    """
    Format bytes to human-readable string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"

def calculate_percentage(part: float, whole: float) -> float:
    """
    Calculate percentage
    """
    if whole == 0:
        return 0.0
    return (part / whole) * 100

def generate_random_string(length: int = 10) -> str:
    """
    Generate random string
    """
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def generate_random_number(min_val: int = 1000, max_val: int = 9999) -> int:
    """
    Generate random number
    """
    return random.randint(min_val, max_val)

def get_function_signature(func: Callable) -> str:
    """
    Get function signature as string
    """
    sig = inspect.signature(func)
    params = []
    
    for param in sig.parameters.values():
        if param.default is inspect.Parameter.empty:
            params.append(param.name)
        else:
            params.append(f"{param.name}={param.default}")
    
    return f"{func.__name__}({', '.join(params)})"

def measure_execution_time(func: Callable) -> Callable:
    """
    Decorator to measure execution time
    """
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        elapsed = time.time() - start_time
        logger.info(f"Function {func.__name__} executed in {elapsed:.4f} seconds")
        return result
    
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start_time
        logger.info(f"Function {func.__name__} executed in {elapsed:.4f} seconds")
        return result
    
    if asyncio.iscoroutinefunction(func):
        return async_wrapper
    else:
        return sync_wrapper