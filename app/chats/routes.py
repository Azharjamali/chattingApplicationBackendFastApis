"""
Chat and messaging routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func
from typing import List
from datetime import datetime
from app.database.session import get_db
from app.models.user import User
from app.models.chat import Chat, ChatMember, Message, ChatType, MessageType
from app.schemas.chat import (
    ChatCreate,
    ChatResponse,
    MessageCreate,
    MessageResponse,
    MessageListResponse,
    ChatMemberResponse
)
from app.core.dependencies import get_current_user
from app.utils.redis_client import redis_service

router = APIRouter(prefix="/chats", tags=["Chats"])


@router.post("", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
async def create_chat(
    chat_data: ChatCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new chat room (one-on-one or group).
    
    - **user_ids**: List of user IDs to add to the chat (excluding current user)
    - **chat_type**: Type of chat (one_on_one or group)
    - **name**: Name for group chats (required for group type)
    """
    # Validate user IDs
    if not chat_data.user_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one user ID is required"
        )
    
    # For one-on-one chat, ensure only one other user
    if chat_data.chat_type == ChatType.ONE_ON_ONE and len(chat_data.user_ids) != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One-on-one chat requires exactly one other user"
        )
    
    # For group chat, name is required
    if chat_data.chat_type == ChatType.GROUP and not chat_data.name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Group chat name is required"
        )
    
    # Check if one-on-one chat already exists
    if chat_data.chat_type == ChatType.ONE_ON_ONE:
        other_user_id = chat_data.user_ids[0]
        existing_chat = db.query(Chat).join(ChatMember).filter(
            and_(
                Chat.chat_type == ChatType.ONE_ON_ONE,
                ChatMember.user_id.in_([current_user.id, other_user_id])
            )
        ).group_by(Chat.id).having(func.count(ChatMember.user_id) == 2).first()
        
        if existing_chat:
            # Return existing chat
            return _format_chat_response(existing_chat, current_user.id, db)
    
    # Verify all users exist
    user_ids_set = set(chat_data.user_ids)
    user_ids_set.add(current_user.id)  # Include current user
    
    users = db.query(User).filter(User.id.in_(user_ids_set)).all()
    if len(users) != len(user_ids_set):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or more users not found"
        )
    
    # Create chat
    new_chat = Chat(
        name=chat_data.name,
        chat_type=chat_data.chat_type,
        created_by=current_user.id
    )
    db.add(new_chat)
    db.flush()
    
    # Add members
    for user_id in user_ids_set:
        member = ChatMember(chat_id=new_chat.id, user_id=user_id)
        db.add(member)
    
    db.commit()
    db.refresh(new_chat)
    
    return _format_chat_response(new_chat, current_user.id, db)


@router.get("", response_model=List[ChatResponse])
async def get_user_chats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all chats for the current user.
    Returns chats with last message and unread count.
    """
    # Get all chats where user is a member
    chats = db.query(Chat).join(ChatMember).filter(
        ChatMember.user_id == current_user.id
    ).order_by(desc(Chat.updated_at)).all()
    
    return [_format_chat_response(chat, current_user.id, db) for chat in chats]


@router.get("/{chat_id}/messages", response_model=MessageListResponse)
async def get_chat_messages(
    chat_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get messages for a specific chat with pagination.
    
    - **chat_id**: ID of the chat
    - **page**: Page number (starts from 1)
    - **page_size**: Number of messages per page (max 100)
    """
    # Verify user is a member of the chat
    membership = db.query(ChatMember).filter(
        and_(
            ChatMember.chat_id == chat_id,
            ChatMember.user_id == current_user.id
        )
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this chat"
        )
    
    # Get total count
    total = db.query(Message).filter(Message.chat_id == chat_id).count()
    
    # Get messages with pagination (newest first)
    offset = (page - 1) * page_size
    messages = db.query(Message).filter(
        Message.chat_id == chat_id
    ).order_by(desc(Message.created_at)).offset(offset).limit(page_size).all()
    
    # Format messages
    message_responses = []
    for msg in reversed(messages):  # Reverse to show oldest first
        is_sent_by_me = msg.sender_id == current_user.id
        message_responses.append({
            "id": msg.id,
            "chat_id": msg.chat_id,
            "sender_id": msg.sender_id,
            "sender_username": msg.sender.username,
            "sender_full_name": msg.sender.full_name,
            "is_sent_by_me": is_sent_by_me,
            "content": msg.content,
            "message_type": msg.message_type,
            "image_url": msg.image_url,
            "is_read": msg.is_read,
            "created_at": msg.created_at
        })
    
    return {
        "messages": message_responses,
        "total": total,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(messages) < total
    }


def _format_chat_response(chat: Chat, user_id: int, db: Session) -> dict:
    """Helper function to format chat response with members and last message."""
    # Get members
    members = db.query(ChatMember).filter(ChatMember.chat_id == chat.id).all()
    member_responses = []
    
    # Determine display name based on chat type
    display_name = chat.name  # Default to group name if exists
    
    for member in members:
        user = db.query(User).filter(User.id == member.user_id).first()
        is_online = redis_service.is_user_online(member.user_id)
        member_responses.append({
            "id": member.id,
            "user_id": member.user_id,
            "username": user.username,
            "full_name": user.full_name,
            "is_online": is_online,
            "joined_at": member.joined_at,
            "last_read_at": member.last_read_at
        })
        
        # For one-on-one chats, set display_name to the other person's name
        if chat.chat_type == ChatType.ONE_ON_ONE and member.user_id != user_id:
            # Use full_name if available, otherwise username
            display_name = user.full_name if user.full_name else user.username
    
    # If display_name is still None (one-on-one with no name), use other person's username
    if not display_name and chat.chat_type == ChatType.ONE_ON_ONE:
        for member in members:
            if member.user_id != user_id:
                user = db.query(User).filter(User.id == member.user_id).first()
                display_name = user.full_name if user.full_name else user.username
                break
    
    # Fallback to "Group Chat" or "Chat" if still None
    if not display_name:
        display_name = chat.name if chat.name else "Group Chat"
    
    # Get last message
    last_message = db.query(Message).filter(
        Message.chat_id == chat.id
    ).order_by(desc(Message.created_at)).first()
    
    last_message_response = None
    if last_message:
        is_sent_by_me = last_message.sender_id == user_id
        last_message_response = {
            "id": last_message.id,
            "chat_id": last_message.chat_id,
            "sender_id": last_message.sender_id,
            "sender_username": last_message.sender.username,
            "sender_full_name": last_message.sender.full_name,
            "is_sent_by_me": is_sent_by_me,
            "content": last_message.content,
            "message_type": last_message.message_type,
            "image_url": last_message.image_url,
            "is_read": last_message.is_read,
            "created_at": last_message.created_at
        }
    
    # Get unread count
    user_membership = db.query(ChatMember).filter(
        and_(
            ChatMember.chat_id == chat.id,
            ChatMember.user_id == user_id
        )
    ).first()
    
    unread_count = 0
    if user_membership and user_membership.last_read_at:
        unread_count = db.query(Message).filter(
            and_(
                Message.chat_id == chat.id,
                Message.sender_id != user_id,
                Message.created_at > user_membership.last_read_at
            )
        ).count()
    elif user_membership:
        # If never read, count all messages from others
        unread_count = db.query(Message).filter(
            and_(
                Message.chat_id == chat.id,
                Message.sender_id != user_id
            )
        ).count()
    
    return {
        "id": chat.id,
        "name": chat.name,
        "display_name": display_name,
        "chat_type": chat.chat_type,
        "created_by": chat.created_by,
        "created_at": chat.created_at,
        "updated_at": chat.updated_at,
        "members": member_responses,
        "last_message": last_message_response,
        "unread_count": unread_count
    }
