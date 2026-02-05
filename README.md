# Real-Time Chat Application Backend

A production-ready real-time chat application backend built with FastAPI, featuring WebSocket support, JWT authentication, PostgreSQL, and Redis integration. Designed to work seamlessly with Flutter mobile applications.

## Features

- 🔐 **JWT Authentication** - Secure user registration, login, and token refresh
- 💬 **Real-Time Messaging** - WebSocket-based real-time chat with instant message delivery
- 👥 **User Management** - User profiles, online status, and contact lists
- 🗨️ **Chat Rooms** - One-on-one and group chat support
- 📸 **Media Messages** - Image upload and sharing
- ✅ **Read Receipts** - Message read status tracking
- ⌨️ **Typing Indicators** - Real-time typing status
- 📡 **Presence** - Online/offline user status
- 📄 **Pagination** - Efficient message loading
- 🚀 **Scalable** - Redis-based message broadcasting for multi-instance deployments

## Tech Stack

- **FastAPI** - Modern Python web framework
- **WebSockets** - Real-time bidirectional communication
- **PostgreSQL** - Relational database with SQLAlchemy ORM
- **Redis** - Online users tracking and message broadcasting
- **JWT** - JSON Web Tokens for authentication
- **Alembic** - Database migrations
- **Pydantic v2** - Data validation
- **Uvicorn** - ASGI server

## Project Structure

```
app/
├── main.py                 # Application entry point
├── core/
│   ├── config.py          # Configuration settings
│   ├── security.py        # JWT and password hashing
│   └── dependencies.py    # FastAPI dependencies
├── auth/
│   └── routes.py         # Authentication endpoints
├── users/
│   └── routes.py         # User management endpoints
├── chats/
│   ├── routes.py         # Chat and message endpoints
│   └── upload.py         # Media upload endpoints
├── websocket/
│   ├── routes.py         # WebSocket handlers
│   └── connection_manager.py  # Connection management
├── database/
│   └── session.py        # Database session management
├── models/
│   ├── user.py          # User model
│   └── chat.py          # Chat and Message models
├── schemas/
│   ├── user.py          # User Pydantic schemas
│   ├── chat.py          # Chat Pydantic schemas
│   └── websocket.py     # WebSocket message schemas
└── utils/
    └── redis_client.py  # Redis service
```

## Installation

### Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Redis 6+

### Setup

1. **Clone the repository**
```bash
cd chatting
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your database and Redis credentials
```

5. **Run database migrations**
```bash
alembic upgrade head
```

6. **Start the server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

## API Endpoints

### Authentication

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepassword",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00"
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "johndoe",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Refresh Token
```http
POST /api/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### Users

#### Get Current User
```http
GET /api/users/me
Authorization: Bearer {access_token}
```

#### Get Users List
```http
GET /api/users?skip=0&limit=100
Authorization: Bearer {access_token}
```

**Response:**
```json
[
  {
    "id": 2,
    "username": "janedoe",
    "email": "jane@example.com",
    "full_name": "Jane Doe",
    "is_online": true
  }
]
```

### Chats

#### Create Chat
```http
POST /api/chats
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "user_ids": [2],
  "chat_type": "one_on_one"
}
```

**For Group Chat:**
```json
{
  "user_ids": [2, 3, 4],
  "chat_type": "group",
  "name": "Project Team"
}
```

#### Get User Chats
```http
GET /api/chats
Authorization: Bearer {access_token}
```

**Response:**
```json
[
  {
    "id": 1,
    "name": null,
    "chat_type": "one_on_one",
    "created_by": 1,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00",
    "members": [...],
    "last_message": {...},
    "unread_count": 2
  }
]
```

#### Get Chat Messages
```http
GET /api/chats/{chat_id}/messages?page=1&page_size=50
Authorization: Bearer {access_token}
```

**Response:**
```json
{
  "messages": [...],
  "total": 100,
  "page": 1,
  "page_size": 50,
  "has_next": true
}
```

### Upload

#### Upload Image
```http
POST /api/upload/image
Authorization: Bearer {access_token}
Content-Type: multipart/form-data

file: [image file]
```

**Response:**
```json
{
  "url": "/uploads/uuid.jpg",
  "filename": "uuid.jpg",
  "size": 102400,
  "content_type": "image/jpeg"
}
```

## WebSocket API

### Connection

**URL:** `ws://host/ws/chat/{chat_id}?token={access_token}`

### Events

#### 1. Send Message
```json
{
  "event": "send_message",
  "data": {
    "content": "Hello, how are you?",
    "message_type": "text"
  }
}
```

**For Image Message:**
```json
{
  "event": "send_message",
  "data": {
    "content": "Check this out!",
    "message_type": "image",
    "image_url": "/uploads/uuid.jpg"
  }
}
```

#### 2. Receive Message
```json
{
  "event": "receive_message",
  "data": {
    "message_id": 123,
    "chat_id": 1,
    "sender_id": 2,
    "sender_username": "janedoe",
    "content": "Hello, how are you?",
    "message_type": "text",
    "image_url": null,
    "created_at": "2024-01-01T12:00:00"
  }
}
```

#### 3. Typing Indicator
```json
{
  "event": "typing",
  "data": {
    "user_id": 2,
    "username": "janedoe",
    "chat_id": 1,
    "is_typing": true
  }
}
```

#### 4. Read Receipt
```json
{
  "event": "read",
  "data": {
    "user_id": 2,
    "chat_id": 1,
    "message_id": 123,
    "read_at": "2024-01-01T12:01:00"
  }
}
```

#### 5. Join Event (Automatic)
```json
{
  "event": "join",
  "data": {
    "user_id": 2,
    "username": "janedoe",
    "chat_id": 1
  }
}
```

#### 6. Leave Event (Automatic)
```json
{
  "event": "leave",
  "data": {
    "user_id": 2,
    "username": "janedoe",
    "chat_id": 1
  }
}
```

#### 7. Online Status
```json
{
  "event": "online_status",
  "data": {
    "chat_id": 1,
    "online_users": [1, 2, 3]
  }
}
```

#### 8. Ping/Pong (Keep-Alive)
```json
{
  "event": "ping",
  "data": {}
}
```

**Response:**
```json
{
  "event": "pong",
  "data": {}
}
```

## Flutter Integration Guide

### 1. Dependencies

Add these dependencies to your `pubspec.yaml`:

```yaml
dependencies:
  http: ^1.1.0
  web_socket_channel: ^2.4.0
  shared_preferences: ^2.2.2
  image_picker: ^1.0.4
  dio: ^5.3.2
```

### 2. API Service Class

Create an API service to handle HTTP requests:

```dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';

class ApiService {
  static const String baseUrl = 'http://your-server:8000';
  
  // Get stored access token
  static Future<String?> getAccessToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('access_token');
  }
  
  // Register user
  static Future<Map<String, dynamic>> register({
    required String username,
    required String email,
    required String password,
    String? fullName,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/auth/register'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'username': username,
        'email': email,
        'password': password,
        'full_name': fullName,
      }),
    );
    
    if (response.statusCode == 201) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Registration failed: ${response.body}');
    }
  }
  
  // Login
  static Future<Map<String, dynamic>> login({
    required String username,
    required String password,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'username': username,
        'password': password,
      }),
    );
    
    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      // Store tokens
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('access_token', data['access_token']);
      await prefs.setString('refresh_token', data['refresh_token']);
      return data;
    } else {
      throw Exception('Login failed: ${response.body}');
    }
  }
  
  // Get current user
  static Future<Map<String, dynamic>> getCurrentUser() async {
    final token = await getAccessToken();
    final response = await http.get(
      Uri.parse('$baseUrl/api/users/me'),
      headers: {
        'Authorization': 'Bearer $token',
      },
    );
    
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to get user: ${response.body}');
    }
  }
  
  // Get users list
  static Future<List<dynamic>> getUsers({int skip = 0, int limit = 100}) async {
    final token = await getAccessToken();
    final response = await http.get(
      Uri.parse('$baseUrl/api/users?skip=$skip&limit=$limit'),
      headers: {
        'Authorization': 'Bearer $token',
      },
    );
    
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to get users: ${response.body}');
    }
  }
  
  // Create chat
  static Future<Map<String, dynamic>> createChat({
    required List<int> userIds,
    required String chatType,
    String? name,
  }) async {
    final token = await getAccessToken();
    final response = await http.post(
      Uri.parse('$baseUrl/api/chats'),
      headers: {
        'Authorization': 'Bearer $token',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        'user_ids': userIds,
        'chat_type': chatType,
        'name': name,
      }),
    );
    
    if (response.statusCode == 201) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to create chat: ${response.body}');
    }
  }
  
  // Get user chats
  static Future<List<dynamic>> getUserChats() async {
    final token = await getAccessToken();
    final response = await http.get(
      Uri.parse('$baseUrl/api/chats'),
      headers: {
        'Authorization': 'Bearer $token',
      },
    );
    
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to get chats: ${response.body}');
    }
  }
  
  // Get chat messages
  static Future<Map<String, dynamic>> getChatMessages({
    required int chatId,
    int page = 1,
    int pageSize = 50,
  }) async {
    final token = await getAccessToken();
    final response = await http.get(
      Uri.parse('$baseUrl/api/chats/$chatId/messages?page=$page&page_size=$pageSize'),
      headers: {
        'Authorization': 'Bearer $token',
      },
    );
    
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to get messages: ${response.body}');
    }
  }
  
  // Upload image
  static Future<Map<String, dynamic>> uploadImage(String imagePath) async {
    final token = await getAccessToken();
    final request = http.MultipartRequest(
      'POST',
      Uri.parse('$baseUrl/api/upload/image'),
    );
    
    request.headers['Authorization'] = 'Bearer $token';
    request.files.add(await http.MultipartFile.fromPath('file', imagePath));
    
    final streamedResponse = await request.send();
    final response = await http.Response.fromStream(streamedResponse);
    
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to upload image: ${response.body}');
    }
  }
}
```

### 3. WebSocket Service Class

Create a WebSocket service for real-time messaging:

```dart
import 'package:web_socket_channel/web_socket_channel.dart';
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';

class WebSocketService {
  static const String baseUrl = 'ws://your-server:8000';
  WebSocketChannel? _channel;
  int? _chatId;
  
  // Connect to chat
  Future<void> connect(int chatId) async {
    _chatId = chatId;
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('access_token');
    
    if (token == null) {
      throw Exception('No access token found');
    }
    
    final uri = Uri.parse('$baseUrl/ws/chat/$chatId?token=$token');
    _channel = WebSocketChannel.connect(uri);
  }
  
  // Send message
  void sendMessage({
    required String content,
    String messageType = 'text',
    String? imageUrl,
  }) {
    if (_channel == null) {
      throw Exception('WebSocket not connected');
    }
    
    _channel!.sink.add(jsonEncode({
      'event': 'send_message',
      'data': {
        'content': content,
        'message_type': messageType,
        'image_url': imageUrl,
      },
    }));
  }
  
  // Send typing indicator
  void sendTyping({required bool isTyping}) {
    if (_channel == null) {
      throw Exception('WebSocket not connected');
    }
    
    _channel!.sink.add(jsonEncode({
      'event': 'typing',
      'data': {
        'is_typing': isTyping,
      },
    }));
  }
  
  // Mark message as read
  void markAsRead({int? messageId}) {
    if (_channel == null) {
      throw Exception('WebSocket not connected');
    }
    
    _channel!.sink.add(jsonEncode({
      'event': 'read',
      'data': {
        'message_id': messageId,
      },
    }));
  }
  
  // Listen to messages
  Stream<Map<String, dynamic>> get messageStream {
    if (_channel == null) {
      throw Exception('WebSocket not connected');
    }
    
    return _channel!.stream.map((data) {
      return jsonDecode(data) as Map<String, dynamic>;
    });
  }
  
  // Send ping (keep-alive)
  void ping() {
    if (_channel == null) {
      return;
    }
    
    _channel!.sink.add(jsonEncode({
      'event': 'ping',
      'data': {},
    }));
  }
  
  // Disconnect
  void disconnect() {
    _channel?.sink.close();
    _channel = null;
    _chatId = null;
  }
}
```

### 4. Example Flutter Chat Screen

```dart
import 'package:flutter/material.dart';
import 'dart:async';
import 'api_service.dart';
import 'websocket_service.dart';

class ChatScreen extends StatefulWidget {
  final int chatId;
  
  const ChatScreen({Key? key, required this.chatId}) : super(key: key);
  
  @override
  _ChatScreenState createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final WebSocketService _wsService = WebSocketService();
  final TextEditingController _messageController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  List<Map<String, dynamic>> _messages = [];
  bool _isTyping = false;
  Timer? _typingTimer;
  
  @override
  void initState() {
    super.initState();
    _connectWebSocket();
    _loadMessages();
  }
  
  Future<void> _connectWebSocket() async {
    try {
      await _wsService.connect(widget.chatId);
      
      _wsService.messageStream.listen((event) {
        setState(() {
          if (event['event'] == 'receive_message') {
            _messages.insert(0, event['data']);
            _scrollToBottom();
          } else if (event['event'] == 'typing') {
            // Handle typing indicator
            final data = event['data'];
            if (data['is_typing'] == true) {
              // Show typing indicator
            }
          } else if (event['event'] == 'read') {
            // Handle read receipt
            final data = event['data'];
            // Update message read status
          }
        });
      });
    } catch (e) {
      print('WebSocket connection error: $e');
    }
  }
  
  Future<void> _loadMessages() async {
    try {
      final response = await ApiService.getChatMessages(
        chatId: widget.chatId,
        page: 1,
        pageSize: 50,
      );
      setState(() {
        _messages = List<Map<String, dynamic>>.from(response['messages']);
      });
      _scrollToBottom();
    } catch (e) {
      print('Error loading messages: $e');
    }
  }
  
  void _sendMessage() {
    final content = _messageController.text.trim();
    if (content.isEmpty) return;
    
    _wsService.sendMessage(content: content);
    _messageController.clear();
    _stopTyping();
  }
  
  void _onTyping() {
    if (!_isTyping) {
      _isTyping = true;
      _wsService.sendTyping(isTyping: true);
    }
    
    _typingTimer?.cancel();
    _typingTimer = Timer(const Duration(seconds: 3), () {
      _stopTyping();
    });
  }
  
  void _stopTyping() {
    if (_isTyping) {
      _isTyping = false;
      _wsService.sendTyping(isTyping: false);
    }
    _typingTimer?.cancel();
  }
  
  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          0,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }
  
  @override
  void dispose() {
    _wsService.disconnect();
    _messageController.dispose();
    _scrollController.dispose();
    _typingTimer?.cancel();
    super.dispose();
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Chat'),
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              reverse: true,
              itemCount: _messages.length,
              itemBuilder: (context, index) {
                final message = _messages[index];
                return _buildMessageBubble(message);
              },
            ),
          ),
          _buildMessageInput(),
        ],
      ),
    );
  }
  
  Widget _buildMessageBubble(Map<String, dynamic> message) {
    final isText = message['message_type'] == 'text';
    
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      child: Align(
        alignment: Alignment.centerRight,
        child: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: Colors.blue,
            borderRadius: BorderRadius.circular(12),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              if (isText)
                Text(
                  message['content'],
                  style: const TextStyle(color: Colors.white),
                )
              else
                Image.network(
                  'http://your-server:8000${message['image_url']}',
                  width: 200,
                ),
              const SizedBox(height: 4),
              Text(
                _formatTime(message['created_at']),
                style: const TextStyle(
                  color: Colors.white70,
                  fontSize: 12,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
  
  Widget _buildMessageInput() {
    return Container(
      padding: const EdgeInsets.all(8),
      decoration: BoxDecoration(
        color: Colors.grey[200],
        boxShadow: [
          BoxShadow(
            color: Colors.grey.withOpacity(0.3),
            spreadRadius: 1,
            blurRadius: 3,
          ),
        ],
      ),
      child: Row(
        children: [
          Expanded(
            child: TextField(
              controller: _messageController,
              onChanged: (_) => _onTyping(),
              decoration: const InputDecoration(
                hintText: 'Type a message...',
                border: InputBorder.none,
                contentPadding: EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 10,
                ),
              ),
            ),
          ),
          IconButton(
            icon: const Icon(Icons.send),
            onPressed: _sendMessage,
          ),
        ],
      ),
    );
  }
  
  String _formatTime(String dateTime) {
    // Format datetime string
    final dt = DateTime.parse(dateTime);
    return '${dt.hour}:${dt.minute.toString().padLeft(2, '0')}';
  }
}
```

### 5. Example JSON Payloads

#### Send Message (WebSocket)
```json
{
  "event": "send_message",
  "data": {
    "content": "Hello, how are you?",
    "message_type": "text"
  }
}
```

#### Receive Message (WebSocket)
```json
{
  "event": "receive_message",
  "data": {
    "message_id": 123,
    "chat_id": 1,
    "sender_id": 2,
    "sender_username": "janedoe",
    "content": "Hello, how are you?",
    "message_type": "text",
    "image_url": null,
    "created_at": "2024-01-01T12:00:00"
  }
}
```

#### Typing Indicator (WebSocket)
```json
{
  "event": "typing",
  "data": {
    "user_id": 2,
    "username": "janedoe",
    "chat_id": 1,
    "is_typing": true
  }
}
```

## Environment Variables

Create a `.env` file with the following variables:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/chatdb
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
API_V1_PREFIX=/api
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=10485760
```

## Database Migrations

### Create a new migration
```bash
alembic revision --autogenerate -m "Description"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migration
```bash
alembic downgrade -1
```

## Running the Server

### Development
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Testing

### Using Swagger UI
Visit `http://localhost:8000/docs` for interactive API documentation.

### Using curl

**Register:**
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"testpass123","full_name":"Test User"}'
```

**Login:**
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass123"}'
```

## Security Considerations

1. **Change SECRET_KEY** in production
2. **Use HTTPS/WSS** in production
3. **Configure CORS** properly for your Flutter app domain
4. **Rate limiting** - Consider adding rate limiting for production
5. **Input validation** - All inputs are validated using Pydantic
6. **Password hashing** - Passwords are hashed using bcrypt
7. **Token expiration** - Access tokens expire after 30 minutes

## Scalability

- **Redis Pub/Sub**: Messages are published to Redis for multi-instance deployments
- **Connection Manager**: Efficiently manages WebSocket connections
- **Database Indexing**: Proper indexes on frequently queried fields
- **Pagination**: All list endpoints support pagination

## License

MIT License

## Support

For issues and questions, please open an issue on the repository.
