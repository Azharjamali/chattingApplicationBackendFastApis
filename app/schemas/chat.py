"""
Pydantic schemas for chat and message-related requests and responses.
"""
from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.models.chat import ChatType, MessageType


class ChatCreate(BaseModel):
    """Schema for creating a new chat."""
    user_ids: List[int]  # For one-on-one: [other_user_id], For group: [user_id1, user_id2, ...]
    chat_type: ChatType = ChatType.ONE_ON_ONE
    name: Optional[str] = None  # Required for group chats


class ChatMemberResponse(BaseModel):
    """Schema for chat member response."""
    id: int
    user_id: int
    username: str
    full_name: Optional[str] = None
    is_online: bool = False
    joined_at: datetime
    last_read_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class ChatResponse(BaseModel):
    """Schema for chat response."""
    id: int
    name: Optional[str] = None
    display_name: str  # For 1-on-1: other person's name, For group: group name
    chat_type: ChatType
    created_by: int
    created_at: datetime
    updated_at: datetime
    members: List[ChatMemberResponse] = []
    last_message: Optional["MessageResponse"] = None
    unread_count: int = 0
    
    model_config = ConfigDict(from_attributes=True)


class MessageCreate(BaseModel):
    """Schema for creating a new message."""
    content: str
    message_type: MessageType = MessageType.TEXT
    image_url: Optional[str] = None  # For image messages


class MessageResponse(BaseModel):
    """Schema for message response."""
    id: int
    chat_id: int
    sender_id: int
    sender_username: str
    sender_full_name: Optional[str] = None
    is_sent_by_me: bool = False  # True if message is sent by current user
    content: str
    message_type: MessageType
    image_url: Optional[str] = None
    is_read: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class MessageListResponse(BaseModel):
    """Schema for paginated message list response."""
    messages: List[MessageResponse]
    total: int
    page: int
    page_size: int
    has_next: bool


class TypingIndicator(BaseModel):
    """Schema for typing indicator."""
    user_id: int
    username: str
    chat_id: int
    is_typing: bool


class ReadReceipt(BaseModel):
    """Schema for read receipt."""
    user_id: int
    chat_id: int
    message_id: int
    read_at: datetime
