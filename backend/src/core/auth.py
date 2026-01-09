from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import logging

from .config import settings
from .models import User
from .database import get_database
from .exceptions import AuthenticationError, AuthorizationError

logger = logging.getLogger(__name__)

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login",
    auto_error=False
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """
    Hash a password
    """
    return pwd_context.hash(password)

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access_token"
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt

def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create a JWT refresh token
    """
    to_encode = data.copy()
    
    # Refresh token expires in 7 days
    expire = datetime.utcnow() + timedelta(days=7)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh_token"
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt

def decode_token(token: str) -> Dict[str, Any]:
    """
    Decode and verify a JWT token
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        # Check token type
        if payload.get("type") not in ["access_token", "refresh_token"]:
            raise AuthenticationError("Invalid token type")
        
        return payload
        
    except JWTError as e:
        raise AuthenticationError(f"Invalid token: {str(e)}")
    except Exception as e:
        raise AuthenticationError(f"Token validation failed: {str(e)}")

async def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
) -> User:
    """
    Dependency to get current authenticated user from token
    """
    if not token:
        raise AuthenticationError("Not authenticated")
    
    try:
        payload = decode_token(token)
        
        # Check if token is access token
        if payload.get("type") != "access_token":
            raise AuthenticationError("Invalid token type")
        
        user_id = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("Invalid token payload")
        
        # Get user from database
        database = get_database()
        user_collection = database.users
        
        user_data = await user_collection.find_one({"_id": user_id})
        if user_data is None:
            raise AuthenticationError("User not found")
        
        user = User(**user_data)
        
        if not user.is_active:
            raise AuthenticationError("User is inactive")
        
        return user
        
    except AuthenticationError:
        raise
    except Exception as e:
        logger.error(f"Error getting current user: {e}")
        raise AuthenticationError("Authentication failed")

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current active user
    """
    if not current_user.is_active:
        raise AuthenticationError("User is inactive")
    return current_user

async def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current admin user
    """
    if current_user.role != "admin":
        raise AuthorizationError("Insufficient permissions")
    return current_user

async def authenticate_user(email: str, password: str) -> Optional[User]:
    """
    Authenticate user with email and password
    """
    database = get_database()
    user_collection = database.users
    
    user_data = await user_collection.find_one({"email": email})
    
    if not user_data:
        return None
    
    user = User(**user_data)
    
    if not verify_password(password, user.hashed_password):
        return None
    
    if not user.is_active:
        raise AuthenticationError("User account is deactivated")
    
    return user

async def create_user(
    email: str,
    password: str,
    full_name: Optional[str] = None,
    role: str = "user"
) -> User:
    """
    Create a new user
    """
    database = get_database()
    user_collection = database.users
    
    # Check if user already exists
    existing_user = await user_collection.find_one({"email": email})
    if existing_user:
        raise AuthenticationError("User with this email already exists")
    
    # Create new user
    hashed_password = get_password_hash(password)
    
    user = User(
        email=email,
        hashed_password=hashed_password,
        full_name=full_name,
        role=role,
        is_active=True
    )
    
    await user.insert()
    return user

async def update_user_password(user: User, new_password: str) -> User:
    """
    Update user password
    """
    user.hashed_password = get_password_hash(new_password)
    user.update_timestamp()
    
    await user.save()
    return user

def generate_password_reset_token(email: str) -> str:
    """
    Generate password reset token
    """
    expire = datetime.utcnow() + timedelta(hours=24)
    
    to_encode = {
        "sub": email,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "password_reset"
    }
    
    token = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return token

def verify_password_reset_token(token: str) -> Optional[str]:
    """
    Verify password reset token and return email
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        if payload.get("type") != "password_reset":
            return None
        
        email = payload.get("sub")
        return email
        
    except JWTError:
        return None

async def refresh_access_token(refresh_token: str) -> Optional[str]:
    """
    Refresh access token using refresh token
    """
    try:
        payload = decode_token(refresh_token)
        
        if payload.get("type") != "refresh_token":
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        # Create new access token
        new_access_token = create_access_token({"sub": user_id})
        
        return new_access_token
        
    except AuthenticationError:
        return None