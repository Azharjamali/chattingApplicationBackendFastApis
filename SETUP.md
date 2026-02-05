# Setup Guide

This guide will help you set up PostgreSQL and Redis for the chat application.

## Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Redis 6+

## macOS Setup

### 1. Install PostgreSQL

Using Homebrew:
```bash
brew install postgresql@14
brew services start postgresql@14
```

Or download from: https://www.postgresql.org/download/macosx/

### 2. Install Redis

Using Homebrew:
```bash
brew install redis
brew services start redis
```

### 3. Create Database and User

#### Option A: Using psql (Recommended)

```bash
# Connect to PostgreSQL as the default user
psql postgres

# In the PostgreSQL prompt, run:
CREATE DATABASE chatdb;
CREATE USER chatuser WITH PASSWORD 'chatpassword';
GRANT ALL PRIVILEGES ON DATABASE chatdb TO chatuser;
ALTER USER chatuser CREATEDB;
\q
```

#### Option B: Using the setup script

Run the provided setup script:
```bash
./setup_db.sh
```

### 4. Configure Environment Variables

Create a `.env` file from the example:
```bash
cp env.example .env
```

Edit `.env` with your actual database credentials:
```env
DATABASE_URL=postgresql://chatuser:chatpassword@localhost:5432/chatdb
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
API_V1_PREFIX=/api
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=10485760
```

**Important:** 
- Replace `chatuser` and `chatpassword` with the credentials you created
- Change `SECRET_KEY` to a secure random string (you can generate one with: `python -c "import secrets; print(secrets.token_urlsafe(32))"`)

### 5. Run Database Migrations

```bash
alembic upgrade head
```

### 6. Start the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use the startup script:
```bash
./run.sh
```

## Troubleshooting

### PostgreSQL Connection Refused

**Error:** `connection to server at "localhost" (::1), port 5432 failed: Connection refused`

**Solution:**
1. Check if PostgreSQL is running:
   ```bash
   brew services list
   # or
   pg_isready
   ```

2. Start PostgreSQL:
   ```bash
   brew services start postgresql@14
   # or
   pg_ctl -D /usr/local/var/postgres start
   ```

### Role Does Not Exist

**Error:** `FATAL: role "user" does not exist`

**Solution:**
1. The default PostgreSQL user on macOS is usually your system username
2. Check your username:
   ```bash
   whoami
   ```

3. Update `.env` to use your system username, or create a new user:
   ```bash
   psql postgres
   CREATE USER your_username WITH PASSWORD 'your_password';
   CREATE DATABASE chatdb OWNER your_username;
   \q
   ```

4. Update `.env`:
   ```env
   DATABASE_URL=postgresql://your_username:your_password@localhost:5432/chatdb
   ```

### Redis Connection Issues

**Error:** Redis connection refused

**Solution:**
1. Check if Redis is running:
   ```bash
   redis-cli ping
   # Should return: PONG
   ```

2. Start Redis:
   ```bash
   brew services start redis
   # or
   redis-server
   ```

### Database Already Exists

If you need to reset the database:

```bash
psql postgres
DROP DATABASE IF EXISTS chatdb;
CREATE DATABASE chatdb;
\q
alembic upgrade head
```

## Quick Setup Script

For a quick setup, you can use this one-liner (adjust credentials as needed):

```bash
# Create database and user
psql postgres -c "CREATE DATABASE chatdb;" -c "CREATE USER chatuser WITH PASSWORD 'chatpassword';" -c "GRANT ALL PRIVILEGES ON DATABASE chatdb TO chatuser;" -c "ALTER USER chatuser CREATEDB;"

# Create .env file
cat > .env << EOF
DATABASE_URL=postgresql://chatuser:chatpassword@localhost:5432/chatdb
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
API_V1_PREFIX=/api
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=10485760
EOF

# Run migrations
alembic upgrade head
```

## Verification

After setup, verify everything works:

1. **Test PostgreSQL connection:**
   ```bash
   psql -U chatuser -d chatdb -c "SELECT version();"
   ```

2. **Test Redis connection:**
   ```bash
   redis-cli ping
   ```

3. **Test the API:**
   ```bash
   curl http://localhost:8000/health
   ```

## Production Considerations

For production deployment:

1. **Use strong SECRET_KEY:** Generate a secure random key
2. **Use environment-specific database credentials**
3. **Enable SSL for PostgreSQL connections**
4. **Configure Redis with authentication**
5. **Set up proper backup strategies**
6. **Use connection pooling**
7. **Configure CORS properly for your Flutter app domain**
