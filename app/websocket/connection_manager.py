"""
WebSocket connection manager for handling multiple connections.
"""
from typing import Dict, Set, List
from fastapi import WebSocket
import json
import asyncio


class ConnectionManager:
    """Manages WebSocket connections for real-time chat."""
    
    def __init__(self):
        # Map of chat_id -> Set of WebSocket connections
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        # Map of WebSocket -> user_id
        self.websocket_to_user: Dict[WebSocket, int] = {}
        # Map of user_id -> Set of WebSockets (user can be in multiple chats)
        self.user_connections: Dict[int, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, chat_id: int, user_id: int):
        """Connect a WebSocket to a chat room."""
        await websocket.accept()
        
        if chat_id not in self.active_connections:
            self.active_connections[chat_id] = set()
        
        self.active_connections[chat_id].add(websocket)
        self.websocket_to_user[websocket] = user_id
        
        if user_id not in self.user_connections:
            self.user_connections[user_id] = set()
        self.user_connections[user_id].add(websocket)
    
    def disconnect(self, websocket: WebSocket, chat_id: int, user_id: int):
        """Disconnect a WebSocket from a chat room."""
        if chat_id in self.active_connections:
            self.active_connections[chat_id].discard(websocket)
            if not self.active_connections[chat_id]:
                del self.active_connections[chat_id]
        
        self.websocket_to_user.pop(websocket, None)
        
        if user_id in self.user_connections:
            self.user_connections[user_id].discard(websocket)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send a message to a specific WebSocket connection."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            print(f"Error sending personal message: {e}")
    
    async def broadcast_to_chat(self, message: dict, chat_id: int, exclude_user_id: int = None):
        """Broadcast a message to all connections in a chat room."""
        if chat_id not in self.active_connections:
            return
        
        disconnected = set()
        for connection in self.active_connections[chat_id]:
            try:
                user_id = self.websocket_to_user.get(connection)
                if user_id != exclude_user_id:
                    await connection.send_json(message)
            except Exception as e:
                print(f"Error broadcasting to chat {chat_id}: {e}")
                disconnected.add(connection)
        
        # Clean up disconnected connections
        for connection in disconnected:
            self.disconnect(connection, chat_id, self.websocket_to_user.get(connection, 0))
    
    async def send_to_user(self, message: dict, user_id: int):
        """Send a message to all WebSocket connections of a specific user."""
        if user_id not in self.user_connections:
            return
        
        disconnected = set()
        for connection in self.user_connections[user_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error sending to user {user_id}: {e}")
                disconnected.add(connection)
        
        # Clean up disconnected connections
        for connection in disconnected:
            # Find chat_id for this connection
            chat_id = None
            for cid, connections in self.active_connections.items():
                if connection in connections:
                    chat_id = cid
                    break
            if chat_id:
                self.disconnect(connection, chat_id, user_id)
    
    def get_online_users_in_chat(self, chat_id: int) -> Set[int]:
        """Get all online user IDs in a specific chat."""
        if chat_id not in self.active_connections:
            return set()
        
        user_ids = set()
        for connection in self.active_connections[chat_id]:
            user_id = self.websocket_to_user.get(connection)
            if user_id:
                user_ids.add(user_id)
        
        return user_ids


# Global connection manager instance
manager = ConnectionManager()
