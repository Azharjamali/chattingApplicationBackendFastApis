"""
User management routes.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserListResponse
from app.core.dependencies import get_current_user
from app.utils.redis_client import redis_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user's profile.
    """
    print(f"\n📡 API Request: GET /api/users/me")
    print(f"   Authenticated User: {current_user.username} (ID: {current_user.id})")
    print(f"   Response: User profile data\n")
    
    return current_user


@router.get("", response_model=List[UserListResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get list of users (for chat contacts).
    Returns users with their online status.
    
    - **skip**: Number of users to skip (pagination)
    - **limit**: Maximum number of users to return
    """
    users = db.query(User).filter(User.id != current_user.id).offset(skip).limit(limit).all()
    
    user_list = []
    for user in users:
        is_online = redis_service.is_user_online(user.id)
        user_list.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "is_online": is_online
        })
    
    return user_list
