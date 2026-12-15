from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from redis.exceptions import RedisError
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .config import settings
from .db import Course, engine, redis_client, sessions
from .library import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with redis_client() as client:
        app.state.redis = client
        try:
            yield
        finally:
            await engine.dispose()


app = FastAPI(title="CanvasGPT", lifespan=lifespan)
app.include_router(router)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])


@app.get("/api/health")
async def health(request: Request) -> dict[str, bool]:
    state = {"database": False, "vector": False, "redis": False, "worker": False}
    try:
        async with sessions() as session:
            state["vector"] = bool(
                await session.scalar(text("SELECT 1 FROM pg_extension WHERE extname='vector'"))
            )
            state["database"] = bool(
                await session.scalar(text("SELECT to_regclass('courses') IS NOT NULL"))
            )
    except (SQLAlchemyError, OSError, TimeoutError):
        pass
    try:
        client = request.app.state.redis
        state["redis"] = await client.ping()
        state["worker"] = bool(await client.exists(settings.heartbeat))
    except RedisError:
        pass
    return state


@app.get("/api/courses")
async def courses():
    async with sessions() as session:
        return [
            {"id": course.id, "name": course.name}
            for course in await session.scalars(select(Course).order_by(Course.id))
        ]
