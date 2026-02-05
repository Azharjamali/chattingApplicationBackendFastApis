"""
FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from app.core.config import settings
from app.database.session import engine, Base
from app.auth.routes import router as auth_router
from app.users.routes import router as users_router
from app.chats.routes import router as chats_router
from app.chats.upload import router as upload_router
from app.websocket.routes import router as websocket_router

# Create FastAPI app
app = FastAPI(
    title="Real-Time Chat API",
    description="Production-ready real-time chat application backend with WebSocket support",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your Flutter app's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory if it doesn't exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

# Mount static files for uploads
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include routers
app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(users_router, prefix=settings.API_V1_PREFIX)
app.include_router(chats_router, prefix=settings.API_V1_PREFIX)
app.include_router(upload_router, prefix=settings.API_V1_PREFIX)
app.include_router(websocket_router)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    # Create tables (in production, use Alembic migrations)
    # Base.metadata.create_all(bind=engine)
    pass


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Real-Time Chat API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
