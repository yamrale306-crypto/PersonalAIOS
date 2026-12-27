"""Personal AI OS - Backend Main Application"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from .config import settings
from .database import create_tables, engine, Base
from .routes.chat import router as chat_router
from .routes.system import router as system_router
from .routes.devices import router as devices_router
from .routes.memory import router as memory_router
from .routes.file_index import router as file_index_router


# Create database tables on startup
create_tables()

app = FastAPI(
    title="Personal AI OS Backend",
    description="Backend service for Personal AI Operating System",
    version="0.1.0",
)

# CORS - localhost only by default for security
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "personal-ai-os-backend"}


# Global exception handler for safe error reporting
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Safe error reporting - never expose stack traces to users."""
    return {
        "error": exc.detail,
        "status_code": exc.status_code,
        "path": request.url.path,
    }, exc.status_code


# Include routers
app.include_router(chat_router, prefix="/api", tags=["chat"])
app.include_router(system_router, prefix="/api", tags=["system"])
app.include_router(devices_router, prefix="/api", tags=["devices"])
app.include_router(memory_router, prefix="/api", tags=["memory"])
app.include_router(file_index_router, prefix="/api", tags=["file_index"])
from .routes.file_index import router as file_index_router


def create_tables():
    """Create database tables on first startup."""
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )