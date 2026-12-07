from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config.settings import settings
from app.database.mongodb import close_mongodb, connect_mongodb
from app.database.postgresql import close_postgresql, init_postgresql
from app.rate_limit import limiter
from app.routers import auth, tasks, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    connect_mongodb()
    await init_postgresql()
    yield
    close_mongodb()
    await close_postgresql()


app = FastAPI(title="SmartTask API", version="1.0.0", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-CSRF-Token"],
    expose_headers=["X-CSRF-Token"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)


@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    if isinstance(exc, RateLimitExceeded):
        return await _rate_limit_exceeded_handler(request, exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/api/health")
@app.get("/")
async def health():
    return {"name": settings.app_name, "status": "healthy"}
