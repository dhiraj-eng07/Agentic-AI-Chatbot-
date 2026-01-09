"""
Validators for AI Productivity Hub
"""
import re
from datetime import datetime, date
from typing import Any, Optional, List, Dict
from email_validator import validate_email, EmailNotValidError
import phonenumbers
from urllib.parse import urlparse
import logging

from core.exceptions import ValidationError

logger = logging.getLogger(__name__)

class Validator:
    """Base validator class"""
    
    @staticmethod
    def validate_email(email: str) -> str:
        """
        Validate email address
        """
        try:
            # Validate email
            validated = validate_email(email, check_deliverability=False)
            return validated.email.lower()
        except EmailNotValidError as e:
            raise ValidationError(f"Invalid email address: {str(e)}")
    
    @staticmethod
    def validate_password(password: str, min_length: int = 8) -> str:
        """
        Validate password strength
        """
        if len(password) < min_length:
            raise ValidationError(f"Password must be at least {min_length} characters long")
        
        # Check for uppercase
        if not re.search(r'[A-Z]', password):
            raise ValidationError("Password must contain at least one uppercase letter")
        
        # Check for lowercase
        if not re.search(r'[a-z]', password):
            raise ValidationError("Password must contain at least one lowercase letter")
        
        # Check for digit
        if not re.search(r'\d', password):
            raise ValidationError("Password must contain at least one digit")
        
        # Check for special character
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError("Password must contain at least one special character")
        
        return password
    
    @staticmethod
    def validate_phone(phone_number: str, country_code: str = "US") -> str:
        """
        Validate phone number
        """
        try:
            parsed = phonenumbers.parse(phone_number, country_code)
            if not phonenumbers.is_valid_number(parsed):
                raise ValidationError("Invalid phone number")
            
            # Format in E.164 format
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        except phonenumbers.NumberParseException as e:
            raise ValidationError(f"Invalid phone number: {str(e)}")
    
    @staticmethod
    def validate_url(url: str, require_https: bool = False) -> str:
        """
        Validate URL
        """
        try:
            parsed = urlparse(url)
            
            if not parsed.scheme:
                # Add https scheme if missing
                url = f"https://{url}"
                parsed = urlparse(url)
            
            if require_https and parsed.scheme != "https":
                raise ValidationError("URL must use HTTPS")
            
            if not parsed.netloc:
                raise ValidationError("Invalid URL")
            
            return url
        except Exception as e:
            raise ValidationError(f"Invalid URL: {str(e)}")
    
    @staticmethod
    def validate_date(date_str: str, date_format: str = "%Y-%m-%d") -> date:
        """
        Validate date string
        """
        try:
            return datetime.strptime(date_str, date_format).date()
        except ValueError:
            raise ValidationError(f"Invalid date format. Expected {date_format}")
    
    @staticmethod
    def validate_datetime(datetime_str: str, datetime_format: str = "%Y-%m-%dT%H:%M:%S") -> datetime:
        """
        Validate datetime string
        """
        try:
            return datetime.strptime(datetime_str, datetime_format)
        except ValueError:
            raise ValidationError(f"Invalid datetime format. Expected {datetime_format}")
    
    @staticmethod
    def validate_json(json_str: str) -> Dict[str, Any]:
        """
        Validate JSON string
        """
        try:
            import json
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValidationError(f"Invalid JSON: {str(e)}")
    
    @staticmethod
    def validate_length(value: str, min_length: int = 1, max_length: int = 255) -> str:
        """
        Validate string length
        """
        if len(value) < min_length:
            raise ValidationError(f"Value must be at least {min_length} characters")
        
        if len(value) > max_length:
            raise ValidationError(f"Value must be at most {max_length} characters")
        
        return value
    
    @staticmethod
    def validate_number(
        value: Any,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        integer_only: bool = False
    ) -> float:
        """
        Validate number
        """
        try:
            num = float(value)
            
            if integer_only and not num.is_integer():
                raise ValidationError("Value must be an integer")
            
            if integer_only:
                num = int(num)
            
            if min_value is not None and num < min_value:
                raise ValidationError(f"Value must be at least {min_value}")
            
            if max_value is not None and num > max_value:
                raise ValidationError(f"Value must be at most {max_value}")
            
            return num
        except (ValueError, TypeError):
            raise ValidationError("Invalid number")
    
    @staticmethod
    def validate_list(
        value: List[Any],
        min_items: int = 0,
        max_items: Optional[int] = None,
        item_validator: Optional[callable] = None
    ) -> List[Any]:
        """
        Validate list
        """
        if not isinstance(value, list):
            raise ValidationError("Value must be a list")
        
        if len(value) < min_items:
            raise ValidationError(f"List must contain at least {min_items} items")
        
        if max_items is not None and len(value) > max_items:
            raise ValidationError(f"List must contain at most {max_items} items")
        
        if item_validator:
            validated_items = []
            for i, item in enumerate(value):
                try:
                    validated_items.append(item_validator(item))
                except ValidationError as e:
                    raise ValidationError(f"Item {i}: {str(e)}")
            return validated_items
        
        return value
    
    @staticmethod
    def validate_dict(
        value: Dict[str, Any],
        required_keys: Optional[List[str]] = None,
        key_validator: Optional[callable] = None,
        value_validator: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Validate dictionary
        """
        if not isinstance(value, dict):
            raise ValidationError("Value must be a dictionary")
        
        if required_keys:
            for key in required_keys:
                if key not in value:
                    raise ValidationError(f"Missing required key: {key}")
        
        validated_dict = {}
        for k, v in value.items():
            validated_key = key_validator(k) if key_validator else k
            validated_value = value_validator(v) if value_validator else v
            validated_dict[validated_key] = validated_value
        
        return validated_dict

class MeetingValidator(Validator):
    """Meeting specific validators"""
    
    @staticmethod
    def validate_meeting_title(title: str) -> str:
        """
        Validate meeting title
        """
        title = title.strip()
        
        if not title:
            raise ValidationError("Meeting title cannot be empty")
        
        if len(title) > 200:
            raise ValidationError("Meeting title cannot exceed 200 characters")
        
        return title
    
    @staticmethod
    def validate_meeting_duration(duration: int) -> int:
        """
        Validate meeting duration
        """
        if duration < 5:
            raise ValidationError("Meeting duration must be at least 5 minutes")
        
        if duration > 480:  # 8 hours
            raise ValidationError("Meeting duration cannot exceed 8 hours")
        
        return duration
    
    @staticmethod
    def validate_participants(participants: List[str]) -> List[str]:
        """
        Validate meeting participants
        """
        if not participants:
            raise ValidationError("Meeting must have at least one participant")
        
        validated_participants = []
        seen = set()
        
        for email in participants:
            try:
                validated_email = Validator.validate_email(email)
                if validated_email in seen:
                    raise ValidationError(f"Duplicate participant: {email}")
                
                validated_participants.append(validated_email)
                seen.add(validated_email)
            except ValidationError as e:
                raise ValidationError(f"Invalid participant email {email}: {str(e)}")
        
        return validated_participants
    
    @staticmethod
    def validate_meeting_time(start_time: datetime, duration: int) -> tuple:
        """
        Validate meeting time
        """
        from datetime import timezone
        
        # Check if start time is in the future
        if start_time < datetime.now(timezone.utc):
            raise ValidationError("Meeting time cannot be in the past")
        
        # Calculate end time
        end_time = start_time + timedelta(minutes=duration)
        
        # Check if meeting is within reasonable bounds (next year)
        max_future = datetime.now(timezone.utc) + timedelta(days=365)
        if start_time > max_future:
            raise ValidationError("Meeting cannot be scheduled more than 1 year in advance")
        
        return start_time, end_time

class TaskValidator(Validator):
    """Task specific validators"""
    
    @staticmethod
    def validate_task_title(title: str) -> str:
        """
        Validate task title
        """
        title = title.strip()
        
        if not title:
            raise ValidationError("Task title cannot be empty")
        
        if len(title) > 200:
            raise ValidationError("Task title cannot exceed 200 characters")
        
        return title
    
    @staticmethod
    def validate_priority(priority: str) -> str:
        """
        Validate task priority
        """
        valid_priorities = ["low", "medium", "high", "critical"]
        
        if priority not in valid_priorities:
            raise ValidationError(f"Invalid priority. Must be one of: {', '.join(valid_priorities)}")
        
        return priority
    
    @staticmethod
    def validate_status(status: str) -> str:
        """
        Validate task status
        """
        valid_statuses = ["pending", "in_progress", "completed", "cancelled", "blocked"]
        
        if status not in valid_statuses:
            raise ValidationError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        
        return status
    
    @staticmethod
    def validate_due_date(due_date: Optional[datetime]) -> Optional[datetime]:
        """
        Validate task due date
        """
        if due_date is None:
            return None
        
        from datetime import timezone
        
        # Check if due date is in the future
        if due_date < datetime.now(timezone.utc):
            raise ValidationError("Due date cannot be in the past")
        
        return due_date

class UserValidator(Validator):
    """User specific validators"""
    
    @staticmethod
    def validate_full_name(name: str) -> str:
        """
        Validate user full name
        """
        name = name.strip()
        
        if not name:
            raise ValidationError("Full name cannot be empty")
        
        if len(name) > 100:
            raise ValidationError("Full name cannot exceed 100 characters")
        
        # Check for valid characters
        if not re.match(r'^[a-zA-Z\s\-\.\']+$', name):
            raise ValidationError("Full name can only contain letters, spaces, hyphens, dots, and apostrophes")
        
        return name
    
    @staticmethod
    def validate_username(username: str) -> str:
        """
        Validate username
        """
        username = username.strip().lower()
        
        if not username:
            raise ValidationError("Username cannot be empty")
        
        if len(username) < 3:
            raise ValidationError("Username must be at least 3 characters")
        
        if len(username) > 30:
            raise ValidationError("Username cannot exceed 30 characters")
        
        # Check for valid characters
        if not re.match(r'^[a-z0-9_]+$', username):
            raise ValidationError("Username can only contain lowercase letters, numbers, and underscores")
        
        return username

class ChatValidator(Validator):
    """Chat specific validators"""
    
    @staticmethod
    def validate_message_content(content: str) -> str:
        """
        Validate chat message content
        """
        content = content.strip()
        
        if not content:
            raise ValidationError("Message cannot be empty")
        
        if len(content) > 5000:
            raise ValidationError("Message cannot exceed 5000 characters")
        
        return content
    
    @staticmethod
    def validate_llm_provider(provider: str) -> str:
        """
        Validate LLM provider
        """
        valid_providers = ["openai", "gemini"]
        
        if provider not in valid_providers:
            raise ValidationError(f"Invalid LLM provider. Must be one of: {', '.join(valid_providers)}")
        
        return provider

class FileValidator(Validator):
    """File upload validators"""
    
    @staticmethod
    def validate_file_size(file_size: int, max_size_mb: int = 10) -> int:
        """
        Validate file size
        """
        max_size_bytes = max_size_mb * 1024 * 1024
        
        if file_size > max_size_bytes:
            raise ValidationError(f"File size cannot exceed {max_size_mb}MB")
        
        return file_size
    
    @staticmethod
    def validate_file_extension(filename: str, allowed_extensions: List[str]) -> str:
        """
        Validate file extension
        """
        if not filename:
            raise ValidationError("Filename cannot be empty")
        
        extension = filename.split('.')[-1].lower() if '.' in filename else ''
        
        if not extension:
            raise ValidationError("File must have an extension")
        
        if extension not in allowed_extensions:
            raise ValidationError(f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}")
        
        return extension
    
    @staticmethod
    def validate_audio_file(filename: str) -> str:
        """
        Validate audio file
        """
        allowed_extensions = ["mp3", "wav", "m4a", "ogg", "flac"]
        return FileValidator.validate_file_extension(filename, allowed_extensions)
    
    @staticmethod
    def validate_document_file(filename: str) -> str:
        """
        Validate document file
        """
        allowed_extensions = ["pdf", "doc", "docx", "txt", "rtf"]
        return FileValidator.validate_file_extension(filename, allowed_extensions)
    
    @staticmethod
    def validate_image_file(filename: str) -> str:
        """
        Validate image file
        """
        allowed_extensions = ["jpg", "jpeg", "png", "gif", "bmp", "webp"]
        return FileValidator.validate_file_extension(filename, allowed_extensions)

def validate_request(data: Dict[str, Any], rules: Dict[str, callable]) -> Dict[str, Any]:
    """
    Validate request data against rules
    """
    validated_data = {}
    errors = {}
    
    for field, validator in rules.items():
        if field not in data:
            errors[field] = "Field is required"
            continue
        
        try:
            validated_data[field] = validator(data[field])
        except ValidationError as e:
            errors[field] = str(e)
        except Exception as e:
            logger.error(f"Validation error for field {field}: {e}")
            errors[field] = "Validation failed"
    
    if errors:
        raise ValidationError("Validation failed", errors=errors)
    
    return validated_data

# Common validation rules
COMMON_RULES = {
    "email": Validator.validate_email,
    "password": lambda x: Validator.validate_password(x, min_length=8),
    "phone": Validator.validate_phone,
    "url": Validator.validate_url,
    "date": lambda x: Validator.validate_date(x, "%Y-%m-%d"),
    "datetime": lambda x: Validator.validate_datetime(x, "%Y-%m-%dT%H:%M:%S"),
    "json": Validator.validate_json,
    "positive_integer": lambda x: Validator.validate_number(x, min_value=1, integer_only=True),
    "non_negative_integer": lambda x: Validator.validate_number(x, min_value=0, integer_only=True),
}

# Export validators
validator = Validator()
meeting_validator = MeetingValidator()
task_validator = TaskValidator()
user_validator = UserValidator()
chat_validator = ChatValidator()
file_validator = FileValidator()