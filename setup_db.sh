#!/bin/bash

# Database Setup Script for Chat Application
# This script creates the database and user for the chat application

set -e

echo "Setting up PostgreSQL database for Chat Application..."
echo ""

# Default values (can be overridden with environment variables)
DB_NAME=${DB_NAME:-chatdb}
DB_USER=${DB_USER:-chatuser}
DB_PASSWORD=${DB_PASSWORD:-chatpassword}

# Check if PostgreSQL is running
if ! pg_isready -q; then
    echo "ERROR: PostgreSQL is not running!"
    echo "Please start PostgreSQL first:"
    echo "  brew services start postgresql@14"
    echo "  or"
    echo "  pg_ctl -D /usr/local/var/postgres start"
    exit 1
fi

echo "PostgreSQL is running ✓"
echo ""

# Check if database already exists
if psql -lqt | cut -d \| -f 1 | grep -qw "$DB_NAME"; then
    echo "Database '$DB_NAME' already exists."
    read -p "Do you want to drop and recreate it? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Dropping existing database..."
        psql postgres -c "DROP DATABASE IF EXISTS $DB_NAME;"
        psql postgres -c "DROP USER IF EXISTS $DB_USER;"
    else
        echo "Keeping existing database. Exiting."
        exit 0
    fi
fi

# Create database and user
echo "Creating database: $DB_NAME"
psql postgres -c "CREATE DATABASE $DB_NAME;" || {
    echo "ERROR: Failed to create database"
    exit 1
}

echo "Creating user: $DB_USER"
psql postgres -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';" || {
    echo "ERROR: Failed to create user"
    exit 1
}

echo "Granting privileges..."
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;"
psql postgres -c "ALTER USER $DB_USER CREATEDB;"

echo ""
echo "✓ Database setup complete!"
echo ""
echo "Database credentials:"
echo "  Database: $DB_NAME"
echo "  User: $DB_USER"
echo "  Password: $DB_PASSWORD"
echo ""
echo "Update your .env file with:"
echo "  DATABASE_URL=postgresql://$DB_USER:$DB_PASSWORD@localhost:5432/$DB_NAME"
echo ""
echo "Next steps:"
echo "  1. Update .env file with the DATABASE_URL above"
echo "  2. Run: alembic upgrade head"
echo "  3. Start the server: uvicorn app.main:app --reload"
