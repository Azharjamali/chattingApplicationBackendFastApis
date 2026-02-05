# Project Structure

```
chatting/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   │
│   ├── core/                      # Core application components
│   │   ├── __init__.py
│   │   ├── config.py              # Configuration settings (Pydantic Settings)
│   │   ├── security.py            # JWT and password hashing utilities
│   │   └── dependencies.py        # FastAPI dependency injection
│   │
│   ├── auth/                      # Authentication module
│   │   ├── __init__.py
│   │   └── routes.py              # Registration, login, token refresh
│   │
│   ├── users/                     # User management module
│   │   ├── __init__.py
│   │   └── routes.py              # User profile and list endpoints
│   │
│   ├── chats/                     # Chat and messaging module
│   │   ├── __init__.py
│   │   ├── routes.py              # Chat creation, message fetching
│   │   └── upload.py              # Image upload endpoint
│   │
│   ├── websocket/                 # WebSocket real-time messaging
│   │   ├── __init__.py
│   │   ├── routes.py              # WebSocket endpoint handlers
│   │   └── connection_manager.py  # WebSocket connection management
│   │
│   ├── database/                  # Database configuration
│   │   ├── __init__.py
│   │   └── session.py             # SQLAlchemy session and Base
│   │
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── user.py                # User model
│   │   └── chat.py                # Chat, ChatMember, Message models
│   │
│   ├── schemas/                   # Pydantic schemas for validation
│   │   ├── __init__.py
│   │   ├── user.py                # User request/response schemas
│   │   ├── chat.py                # Chat and message schemas
│   │   └── websocket.py           # WebSocket message schemas
│   │
│   └── utils/                     # Utility functions
│       ├── __init__.py
│       └── redis_client.py        # Redis service for online users
│
├── alembic/                       # Database migrations
│   ├── versions/                  # Migration files (auto-generated)
│   ├── env.py                     # Alembic environment configuration
│   └── script.py.mako             # Migration template
│
├── uploads/                       # Uploaded files directory (created at runtime)
│
├── requirements.txt               # Python dependencies
├── alembic.ini                    # Alembic configuration
├── .env                           # Environment variables (create from env.example)
├── env.example                    # Example environment variables
├── .gitignore                     # Git ignore rules
├── run.sh                         # Startup script
├── README.md                      # Comprehensive documentation
└── PROJECT_STRUCTURE.md           # This file
```

## Key Components

### 1. Authentication (`app/auth/`)
- User registration with email/username validation
- Login with JWT token generation
- Token refresh mechanism
- Secure password hashing with bcrypt

### 2. User Management (`app/users/`)
- Get current user profile
- List all users with online status
- User presence tracking via Redis

### 3. Chat & Messaging (`app/chats/`)
- Create one-on-one and group chats
- Fetch user's chat rooms with last message
- Paginated message fetching
- Image upload functionality

### 4. WebSocket (`app/websocket/`)
- Real-time message sending/receiving
- Typing indicators
- Read receipts
- User join/leave events
- Online status broadcasting
- Connection management with automatic cleanup

### 5. Database Models (`app/models/`)
- **User**: User accounts with authentication
- **Chat**: Chat rooms (one-on-one or group)
- **ChatMember**: User membership in chats
- **Message**: Messages with text/image support

### 6. Core Utilities (`app/core/`)
- Configuration management with environment variables
- JWT token creation and validation
- Password hashing and verification
- FastAPI dependency injection

### 7. Redis Integration (`app/utils/redis_client.py`)
- Online user tracking
- Chat presence management
- Typing indicator storage
- Message broadcasting (for multi-instance deployments)

## API Endpoints Summary

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get tokens
- `POST /api/auth/refresh` - Refresh access token

### Users
- `GET /api/users/me` - Get current user
- `GET /api/users` - Get users list

### Chats
- `POST /api/chats` - Create chat
- `GET /api/chats` - Get user chats
- `GET /api/chats/{chat_id}/messages` - Get chat messages

### Upload
- `POST /api/upload/image` - Upload image

### WebSocket
- `ws://host/ws/chat/{chat_id}?token={token}` - Real-time chat connection

## Database Schema

### Users Table
- id (PK)
- username (unique)
- email (unique)
- hashed_password
- full_name
- is_active
- created_at
- updated_at

### Chats Table
- id (PK)
- name (nullable, for groups)
- chat_type (one_on_one/group)
- created_by (FK -> users.id)
- created_at
- updated_at

### Chat Members Table
- id (PK)
- chat_id (FK -> chats.id)
- user_id (FK -> users.id)
- joined_at
- last_read_at

### Messages Table
- id (PK)
- chat_id (FK -> chats.id)
- sender_id (FK -> users.id)
- content
- message_type (text/image)
- image_url (nullable)
- is_read
- created_at

## Environment Variables

See `env.example` for all required environment variables:
- Database connection string
- Redis connection string
- JWT secret key and expiration
- Upload directory and size limits

## Getting Started

1. Install dependencies: `pip install -r requirements.txt`
2. Configure `.env` file
3. Run migrations: `alembic upgrade head`
4. Start server: `uvicorn app.main:app --reload`

Or use the startup script: `./run.sh`
