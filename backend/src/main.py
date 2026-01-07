"""FastAPI application entry point."""
from dotenv import load_dotenv
load_dotenv()

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from src.core.config import settings
from src.core.database import init_db
from src.api.auth import router as auth_router
from src.api.tasks import router as tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for startup and shutdown.

    Args:
        app: FastAPI application instance
    """
    # Startup
    await init_db()
    yield
    # Shutdown (if needed)


# Create FastAPI application
app = FastAPI(
    title="Todo Application API",
    description="RESTful API for Phase 2 Todo Application with JWT authentication",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(auth_router)
app.include_router(tasks_router)


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Status message
    """
    return {"status": "healthy"}


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    """
    Root endpoint.

    Returns:
        Welcome message
    """
    return {
        "message": "Todo Application API",
        "docs": "/docs",
        "health": "/health"
    }


@app.middleware("http")
async def auth_token_extractor(request: Request, call_next):
    """
    Extract Authorization header and attach to request state for dependencies.

    Args:
        request: Incoming request
        call_next: Next middleware/route handler

    Returns:
        Response from next handler
    """
    authorization = request.headers.get("Authorization")
    if authorization:
        request.state.token = authorization
    else:
        request.state.token = None

    response = await call_next(request)
    return response

