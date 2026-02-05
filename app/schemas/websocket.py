"""
Pydantic schemas for WebSocket message payloads.
"""
from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime
from app.models.chat import MessageType


class WebSocketMessage(BaseModel):
    """Base WebSocket message schema."""
    event: str
    data: dict


class SendMessageEvent(BaseModel):
    """Schema for send_message WebSocket event."""
    event: Literal["send_message"] = "send_message"
    data: dict  # Contains: chat_id, content, message_type, image_url


class ReceiveMessageEvent(BaseModel):
    """Schema for receive_message WebSocket event."""
    event: Literal["receive_message"] = "receive_message"
    data: dict  # Contains: message_id, chat_id, sender_id, sender_username, content, message_type, image_url, created_at


class TypingEvent(BaseModel):
    """Schema for typing WebSocket event."""
    event: Literal["typing"] = "typing"
    data: dict  # Contains: user_id, username, chat_id, is_typing


class ReadEvent(BaseModel):
    """Schema for read WebSocket event."""
    event: Literal["read"] = "read"
    data: dict  # Contains: user_id, chat_id, message_id, read_at


class JoinEvent(BaseModel):
    """Schema for join WebSocket event."""
    event: Literal["join"] = "join"
    data: dict  # Contains: user_id, username, chat_id


class LeaveEvent(BaseModel):
    """Schema for leave WebSocket event."""
    event: Literal["leave"] = "leave"
    data: dict  # Contains: user_id, username, chat_id


class OnlineStatusEvent(BaseModel):
    """Schema for online status WebSocket event."""
    event: Literal["online_status"] = "online_status"
    data: dict  # Contains: user_id, is_online
