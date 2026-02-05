"""
Dependency injection utilities for FastAPI routes.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.core.security import decode_token

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Get the current authenticated user from JWT token.
    Raises 401 if token is invalid or user not found.
    """
    token = credentials.credentials
    
    print("\n" + "="*60)
    print("🔐 AUTHENTICATION REQUEST")
    print("="*60)
    print(f"📥 Received Token: {token[:50]}..." if len(token) > 50 else f"📥 Received Token: {token}")
    print(f"📏 Token Length: {len(token)} characters")
    print(f"✅ Required Format: Authorization: Bearer <access_token>")
    print(f"✅ Required Token Type: access (not refresh)")
    print("-"*60)
    
    # Check token format (should have 3 parts separated by dots)
    token_parts = token.split('.')
    print(f"🔍 Token Structure: {len(token_parts)} parts (expected: 3)")
    if len(token_parts) != 3:
        print(f"❌ Invalid Token Format: JWT tokens must have 3 parts separated by dots")
        print(f"   Received: {len(token_parts)} parts")
        print("="*60 + "\n")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token format",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = decode_token(token)
    
    if payload is None:
        print("❌ Token Decode Failed: Invalid or expired token")
        print("="*60 + "\n")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    print(f"📋 Token Payload: {payload}")
    token_type = payload.get("type")
    print(f"🔑 Token Type: {token_type}")
    
    if token_type != "access":
        print(f"❌ Invalid Token Type: Expected 'access', got '{token_type}'")
        print("💡 Tip: Use access_token from login response, not refresh_token")
        print("="*60 + "\n")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id_str = payload.get("sub")
    print(f"👤 User ID from Token (string): {user_id_str}")
    
    if user_id_str is None:
        print("❌ User ID Missing: Token payload missing 'sub' field")
        print("="*60 + "\n")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Convert string user_id to int for database query
    try:
        user_id = int(user_id_str)
    except (ValueError, TypeError):
        print(f"❌ Invalid User ID Format: '{user_id_str}' cannot be converted to integer")
        print("="*60 + "\n")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if user is None:
        print(f"❌ User Not Found: User ID {user_id} does not exist in database")
        print("="*60 + "\n")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    print(f"✅ Authentication Successful")
    print(f"   User: {user.username} (ID: {user.id})")
    print(f"   Email: {user.email}")
    print(f"   Active: {user.is_active}")
    print("="*60 + "\n")
    
    return user


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Get the current user if token is provided, otherwise return None.
    Used for optional authentication scenarios.
    """
    if credentials is None:
        return None
    
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload is None or payload.get("type") != "access":
        return None
    
    user_id: int = payload.get("sub")
    if user_id is None:
        return None
    
    user = db.query(User).filter(User.id == user_id).first()
    return user
