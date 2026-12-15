"""Private library endpoints. Uploaded documents never leave the local stack."""

import hashlib
from datetime import datetime
from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, Response, UploadFile
from pydantic import BaseModel, ConfigDict
from redis.exceptions import RedisError
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from .config import settings
from .db import Course, Document, Page, sessions

router = APIRouter(prefix="/api")
MAX_BYTES = 25 * 1024 * 1024


class DocumentInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    names: list[str]
    status: str
    page_count: int | None
    message: str | None
    added_at: datetime
    duplicate: bool = False


class SearchHit(BaseModel):
    document_id: UUID
    name: str
    page: int
    snippet: str


@router.get("/courses/{course_id}/documents")
async def documents(course_id: int) -> list[DocumentInfo]:
    async with sessions() as session:
        rows = await session.scalars(
            select(Document)
            .where(Document.course_id == course_id)
            .order_by(Document.added_at.desc())
        )
        return [DocumentInfo.model_validate(row) for row in rows]


@router.post("/courses/{course_id}/documents", status_code=201)
async def upload(
    course_id: int, file: UploadFile, request: Request, response: Response
) -> DocumentInfo:
    # Browsers cannot send this custom header cross-origin without a successful preflight.
    if request.headers.get("X-CanvasGPT") != "library":
        raise HTTPException(403, "Use the local library to import files.")
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Choose a PDF of 25 MB or less.")
    if not data.startswith(b"%PDF-"):
        raise HTTPException(415, "Choose a valid PDF.")
    digest = hashlib.sha256(data).hexdigest()
    name = (file.filename or "Document.pdf").replace("\\", "/").split("/")[-1].strip()[:255]
    name = name.replace("\x00", "") or "Document.pdf"

    async with sessions.begin() as session:
        if not await session.get(Course, course_id):
            raise HTTPException(404, "Course not found.")
        statement = (
            insert(Document)
            .values(course_id=course_id, digest=digest, names=[name], content=data, status="queued")
            .on_conflict_do_nothing(index_elements=["course_id", "digest"])
            .returning(Document)
        )
        document = await session.scalar(statement)
        if document is None:
            existing = await session.scalar(
                select(Document)
                .where(Document.course_id == course_id, Document.digest == digest)
                .with_for_update()
            )
            if name not in existing.names:
                existing.names = [*existing.names, name]
            response.status_code = 200
            return DocumentInfo.model_validate(existing).model_copy(update={"duplicate": True})

    # A wakeup is just a hint. The committed row survives a Redis outage.
    try:
        async with request.app.state.redis.pipeline() as pipe:
            pipe.lpush(settings.notifications, "1").ltrim(settings.notifications, 0, 0)
            pipe.expire(settings.notifications, 60)
            await pipe.execute()
    except RedisError:
        pass
    return DocumentInfo.model_validate(document)


@router.get("/documents/{document_id}/file")
async def original(document_id: UUID):
    async with sessions() as session:
        row = (
            await session.execute(
                select(Document.names, Document.content).where(Document.id == document_id)
            )
        ).first()
        if row is None:
            raise HTTPException(404, "Document not found.")
        return Response(
            row.content,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "inline; filename*=UTF-8''" + quote(row.names[0], safe=""),
                "X-Content-Type-Options": "nosniff",
                "Cache-Control": "private, no-store",
            },
        )


def excerpt(body: str, q: str) -> str:
    start = max(0, body.lower().find(q.lower()) - 80)
    end = start + len(q) + 170
    return ("…" if start else "") + body[start:end] + ("…" if end < len(body) else "")


@router.get("/courses/{course_id}/search")
async def search(course_id: int, q: str = Query(min_length=1, max_length=120)) -> list[SearchHit]:
    q = " ".join(q.split())
    if not q:
        return []
    stmt = (
        select(Page, Document.names)
        .join(Document)
        .where(Document.course_id == course_id, Page.body.icontains(q, autoescape=True))
        .order_by(Document.added_at.desc(), Page.number)
        .limit(50)
    )
    async with sessions() as session:
        return [
            SearchHit(
                document_id=page.document_id,
                name=names[0],
                page=page.number,
                snippet=excerpt(page.body, q),
            )
            for page, names in await session.execute(stmt)
        ]
