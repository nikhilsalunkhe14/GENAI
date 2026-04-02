"""
Authentication service with JWT token lifecycle management.
"""
from datetime import datetime, timedelta
from typing import Optional, Dict
import logging
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.settings import settings
from app.core.exceptions import AuthenticationException, TokenExpiredException
from app.core.database import db_manager

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


class AuthService:
    """Authentication and JWT token management."""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt."""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash."""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(email: str) -> str:
        """Create access token with expiration."""
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode = {"sub": email, "exp": expire, "type": "access"}
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(email: str) -> str:
        """Create refresh token with longer expiration."""
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode = {"sub": email, "exp": expire, "type": "refresh"}
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Dict:
        """
        Verify and decode JWT token.
        
        Returns:
            Token payload with email
            
        Raises:
            TokenExpiredException: If token expired
            AuthenticationException: If token invalid
        """
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            email: str = payload.get("sub")
            token_type: str = payload.get("type", "access")
            
            if email is None:
                raise AuthenticationException("Invalid token: missing email")
            
            return {"email": email, "type": token_type}
        except JWTError as e:
            if "expired" in str(e).lower():
                raise TokenExpiredException()
            raise AuthenticationException(f"Invalid token: {str(e)}")
    
    @staticmethod
    async def refresh_access_token(refresh_token: str) -> str:
        """
        Generate new access token using valid refresh token.
        
        Args:
            refresh_token: Valid refresh token
            
        Returns:
            New access token
        """
        payload = AuthService.verify_token(refresh_token)
        
        if payload.get("type") != "refresh":
            raise AuthenticationException("Invalid refresh token")
        
        return AuthService.create_access_token(payload["email"])


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """
    Dependency to extract and verify current user from bearer token.
    
    Args:
        credentials: HTTP bearer credentials
        
    Returns:
        Current user info (email)
    """
    token = credentials.credentials
    payload = AuthService.verify_token(token)
    
    # Verify user still exists in database
    db = db_manager.get_db()
    user = await db.users.find_one({"email": payload["email"]})
    
    if not user:
        raise AuthenticationException("User not found")
    
    return payload


# Global service instance
auth_service = AuthService()