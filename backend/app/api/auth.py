"""
Authentication API routes.
"""
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import UserRegister, UserLogin, TokenResponse
from app.core.exceptions import UserAlreadyExistsException, AuthenticationException
from app.core.database import db_manager
from app.core.settings import settings
from app.services.auth import auth_service, get_current_user
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserRegister) -> dict:
    """
    Register a new user.
    
    Args:
        user_data: User registration credentials
        
    Returns:
        Access and refresh tokens (also set as secure HttpOnly cookies)
    """
    db = db_manager.get_db()
    
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise UserAlreadyExistsException(email=user_data.email)
    
    # Create new user
    # Truncate password if too long for bcrypt (72 bytes max)
    password = user_data.password[:72] if len(user_data.password.encode('utf-8')) > 72 else user_data.password
    hashed_password = auth_service.hash_password(password)
    user_doc = {
        "email": user_data.email,
        "hashed_password": hashed_password,
        "created_at": datetime.utcnow(),
    }
    
    await db.users.insert_one(user_doc)
    
    # Generate tokens
    access_token = auth_service.create_access_token(user_data.email)
    refresh_token = auth_service.create_refresh_token(user_data.email)
    
    logger.info(f"User registered: {user_data.email}")
    
    response = {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": 30 * 60,  # 30 minutes
    }
    
    # set cookies in JSONResponse
    from fastapi.responses import JSONResponse
    resp = JSONResponse(content=response)
    resp.set_cookie("access_token", access_token, httponly=True, secure=not settings.DEBUG, max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES*60)
    resp.set_cookie("refresh_token", refresh_token, httponly=True, secure=not settings.DEBUG, max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS*24*3600)
    return resp


@router.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin) -> dict:
    """
    Login user and return tokens.
    
    Args:
        user_data: User login credentials
        
    Returns:
        Access and refresh tokens
    """
    db = db_manager.get_db()
    
    # Find user
    user = await db.users.find_one({"email": user_data.email})
    if not user:
        raise AuthenticationException("Invalid credentials")
    
    # Verify password
    if not auth_service.verify_password(user_data.password, user["hashed_password"]):
        raise AuthenticationException("Invalid credentials")
    
    # Generate tokens
    access_token = auth_service.create_access_token(user_data.email)
    refresh_token = auth_service.create_refresh_token(user_data.email)
    
    logger.info(f"User logged in: {user_data.email}")
    
    response = {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": 30 * 60,
    }
    from fastapi.responses import JSONResponse
    resp = JSONResponse(content=response)
    resp.set_cookie("access_token", access_token, httponly=True, secure=not settings.DEBUG, max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES*60)
    resp.set_cookie("refresh_token", refresh_token, httponly=True, secure=not settings.DEBUG, max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS*24*3600)
    return resp


@router.post("/refresh", response_model=TokenResponse)
async def refresh(refresh_token: str) -> dict:
    """
    Refresh access token using refresh token.
    
    Args:
        refresh_token: Valid refresh token
        
    Returns:
        New access token
    """
    new_access_token = await auth_service.refresh_access_token(refresh_token)
    new_refresh_token = auth_service.create_refresh_token(
        auth_service.verify_token(refresh_token)["email"]
    )
    
    response = {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "expires_in": 30 * 60,
    }
    from fastapi.responses import JSONResponse
    resp = JSONResponse(content=response)
    resp.set_cookie("access_token", new_access_token, httponly=True, secure=not settings.DEBUG, max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES*60)
    resp.set_cookie("refresh_token", new_refresh_token, httponly=True, secure=not settings.DEBUG, max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS*24*3600)
    return resp


@router.get("/me")
async def get_profile(current_user: dict = __import__('fastapi').Depends(get_current_user)) -> dict:
    """Get current user profile."""
    db = db_manager.get_db()
    user = await db.users.find_one({"email": current_user["email"]})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "created_at": user["created_at"],
    }