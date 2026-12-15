from datetime import datetime
from uuid import UUID, uuid4

from redis.asyncio import Redis
from sqlalchemy import ARRAY, DateTime, ForeignKey, Text, UniqueConstraint, func
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from .config import settings

engine = create_async_engine(
    settings.database_url, pool_pre_ping=True, hide_parameters=True, connect_args={"timeout": 3}
)
sessions = async_sessionmaker(engine, expire_on_commit=False)


def redis_client() -> Redis:
    return Redis(
        host="127.0.0.1", port=settings.redis_port, socket_connect_timeout=2, socket_timeout=6
    )


class Base(DeclarativeBase):
    pass


class Course(Base):
    __tablename__ = "courses"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = (UniqueConstraint("course_id", "digest"),)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    names: Mapped[list[str]] = mapped_column(ARRAY(Text))
    digest: Mapped[str]
    # Small local prototype. Only fetch bytes for extraction or viewing.
    content: Mapped[bytes] = mapped_column(deferred=True)
    status: Mapped[str] = mapped_column(index=True)
    page_count: Mapped[int | None]
    message: Mapped[str | None]
    added_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Page(Base):
    __tablename__ = "pages"
    document_id: Mapped[UUID] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True
    )
    number: Mapped[int] = mapped_column(primary_key=True)
    body: Mapped[str]
