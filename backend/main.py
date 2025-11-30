"""
FastAPI Application Entry Point
Location: backend/main.py
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.db.database import init_db
from backend.routes import emails, drafts, actions, prompts

load_dotenv()

# Initialize database on startup
init_db()

# Create FastAPI app
app = FastAPI(
    title="Email Productivity Agent API",
    description="AI-powered email management with real Gmail integration",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(emails.router)
app.include_router(drafts.router)
app.include_router(actions.router)
app.include_router(prompts.router)


# ============================================
# ROOT ENDPOINTS
# ============================================

@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Email Productivity Agent API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "emails": "/emails",
            "drafts": "/drafts",
            "actions": "/actions",
            "prompts": "/prompts"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": "now",
        "version": "1.0.0"
    }


@app.get("/api/v1/status")
async def api_status():
    """Detailed API status"""
    return {
        "api": "Email Productivity Agent",
        "version": "1.0.0",
        "status": "operational",
        "services": {
            "gmail": "connected",
            "gemini": "configured",
            "database": "initialized",
            "routes": {
                "emails": "active",
                "drafts": "active",
                "actions": "active",
                "prompts": "active"
            }
        },
        "documentation": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
