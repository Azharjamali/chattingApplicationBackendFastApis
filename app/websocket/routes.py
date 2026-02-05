"""
WebSocket routes for real-time chat messaging.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
import json
from app.database.session import SessionLocal
from app.models.user import User
from app.models.chat import Chat, ChatMember, Message, MessageType
from app.core.security import decode_token
from app.websocket.connection_manager import manager
from app.utils.redis_client import redis_service

router = APIRouter()


@router.websocket("/ws/chat/{chat_id}")
async def websocket_chat_endpoint(
    websocket: WebSocket,
    chat_id: int,
    token: str = Query(...)
):
    """
    WebSocket endpoint for real-time chat messaging.
    
    URL: ws://host/ws/chat/{chat_id}?token=JWT_TOKEN
    
    Events:
    - send_message: Send a message
    - typing: Send typing indicator
    - read: Mark messages as read
    - join: Join the chat (automatic on connect)
    - leave: Leave the chat (automatic on disconnect)
    """
    # Create database session
    db = SessionLocal()
    
    try:
        # Authenticate user from token
        payload = decode_token(token)
        if payload is None or payload.get("type") != "access":
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        user_id: int = payload.get("sub")
        if user_id is None:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # Get user from database
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # Verify user is a member of the chat
        membership = db.query(ChatMember).filter(
            ChatMember.chat_id == chat_id,
            ChatMember.user_id == user_id
        ).first()
        
        if not membership:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            db.close()
            return
        
        # Connect to chat room
        await manager.connect(websocket, chat_id, user_id)
        
        # Mark user as online
        redis_service.set_user_online(user_id, chat_id)
        
        # Broadcast join event
        await manager.broadcast_to_chat(
            {
                "event": "join",
                "data": {
                    "user_id": user_id,
                    "username": user.username,
                    "chat_id": chat_id
                }
            },
            chat_id,
            exclude_user_id=user_id
        )
        
        # Send online users list to the newly connected user
        online_users = manager.get_online_users_in_chat(chat_id)
        await manager.send_personal_message(
            {
                "event": "online_status",
                "data": {
                    "chat_id": chat_id,
                    "online_users": list(online_users)
                }
            },
            websocket
        )
        
        try:
            while True:
                # Receive message from client
                data = await websocket.receive_json()
                event = data.get("event")
                
                if event == "send_message":
                    # Handle send message event
                    message_data = data.get("data", {})
                    content = message_data.get("content")
                    message_type = message_data.get("message_type", "text")
                    image_url = message_data.get("image_url")
                    
                    if not content and message_type == "text":
                        await manager.send_personal_message(
                            {
                                "event": "error",
                                "data": {"message": "Message content is required"}
                            },
                            websocket
                        )
                        continue
                    
                    # Create message in database (create new session for this operation)
                    db_session = SessionLocal()
                    try:
                        new_message = Message(
                            chat_id=chat_id,
                            sender_id=user_id,
                            content=content or "",
                            message_type=MessageType(message_type),
                            image_url=image_url,
                            is_read=False
                        )
                        db_session.add(new_message)
                        
                        # Update chat updated_at
                        chat = db_session.query(Chat).filter(Chat.id == chat_id).first()
                        if chat:
                            chat.updated_at = datetime.utcnow()
                        
                        db_session.commit()
                        db_session.refresh(new_message)
                        
                        # Store message data before closing session
                        message_id = new_message.id
                        message_chat_id = new_message.chat_id
                        message_sender_id = new_message.sender_id
                        message_content = new_message.content
                        message_type_value = new_message.message_type.value
                        message_image_url = new_message.image_url
                        message_created_at = new_message.created_at.isoformat()
                        
                        # Get sender full name (user object is already available from auth)
                        sender_full_name = user.full_name
                    finally:
                        db_session.close()
                    
                    # Broadcast message to all users in chat
                    # Each recipient will determine is_sent_by_me based on their own user_id
                    message_response = {
                        "event": "receive_message",
                        "data": {
                            "message_id": message_id,
                            "chat_id": message_chat_id,
                            "sender_id": message_sender_id,
                            "sender_username": user.username,
                            "sender_full_name": sender_full_name,
                            "content": message_content,
                            "message_type": message_type_value,
                            "image_url": message_image_url,
                            "created_at": message_created_at
                        }
                    }
                    
                    await manager.broadcast_to_chat(message_response, chat_id)
                    
                    # Publish to Redis for other servers (if using multiple instances)
                    redis_service.publish_message(chat_id, message_response)
                
                elif event == "typing":
                    # Handle typing indicator
                    typing_data = data.get("data", {})
                    is_typing = typing_data.get("is_typing", True)
                    
                    # Set typing in Redis
                    redis_service.set_typing(user_id, chat_id, is_typing)
                    
                    # Broadcast typing indicator
                    await manager.broadcast_to_chat(
                        {
                            "event": "typing",
                            "data": {
                                "user_id": user_id,
                                "username": user.username,
                                "chat_id": chat_id,
                                "is_typing": is_typing
                            }
                        },
                        chat_id,
                        exclude_user_id=user_id
                    )
                
                elif event == "read":
                    # Handle read receipt
                    read_data = data.get("data", {})
                    message_id = read_data.get("message_id")
                    
                    # Use new session for database operations
                    db_session = SessionLocal()
                    try:
                        if message_id:
                            # Mark specific message as read
                            message = db_session.query(Message).filter(
                                Message.id == message_id,
                                Message.chat_id == chat_id
                            ).first()
                            
                            if message and message.sender_id != user_id:
                                message.is_read = True
                        else:
                            # Mark all messages in chat as read
                            db_session.query(Message).filter(
                                Message.chat_id == chat_id,
                                Message.sender_id != user_id
                            ).update({"is_read": True})
                        
                        # Update last_read_at for user
                        membership = db_session.query(ChatMember).filter(
                            ChatMember.chat_id == chat_id,
                            ChatMember.user_id == user_id
                        ).first()
                        if membership:
                            membership.last_read_at = datetime.utcnow()
                        
                        db_session.commit()
                    finally:
                        db_session.close()
                    
                    # Broadcast read receipt
                    await manager.broadcast_to_chat(
                        {
                            "event": "read",
                            "data": {
                                "user_id": user_id,
                                "chat_id": chat_id,
                                "message_id": message_id,
                                "read_at": datetime.utcnow().isoformat()
                            }
                        },
                        chat_id,
                        exclude_user_id=user_id
                    )
                
                elif event == "ping":
                    # Handle ping for connection keep-alive
                    await manager.send_personal_message(
                        {
                            "event": "pong",
                            "data": {}
                        },
                        websocket
                    )
        
        except WebSocketDisconnect:
            # Handle disconnect
            manager.disconnect(websocket, chat_id, user_id)
            redis_service.set_user_offline(user_id, chat_id)
            
            # Broadcast leave event
            await manager.broadcast_to_chat(
                {
                    "event": "leave",
                    "data": {
                        "user_id": user_id,
                        "username": user.username,
                        "chat_id": chat_id
                    }
                },
                chat_id
            )
        
        except Exception as e:
            print(f"WebSocket error: {e}")
            manager.disconnect(websocket, chat_id, user_id)
            redis_service.set_user_offline(user_id, chat_id)
            try:
                await websocket.close()
            except:
                pass
    finally:
        db.close()
