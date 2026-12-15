"""Persisted work lives in PostgreSQL. Redis handles wakeups and liveness."""

import asyncio
import json
import logging
import sys

from redis.exceptions import RedisError
from sqlalchemy import select
from sqlalchemy.orm import undefer

from .config import settings
from .db import Document, Page, engine, redis_client, sessions

logger = logging.getLogger(__name__)


async def extract_pages(data: bytes) -> list[str]:
    process = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "canvasgpt.extract",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    try:
        output, _ = await asyncio.wait_for(process.communicate(data), timeout=60)
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
    if process.returncode:
        raise ValueError("PDF extraction failed")
    return json.loads(output)


async def run_once() -> bool:
    # One short transaction owns both the claim and result. A crash releases
    # the row lock, leaving no orphaned or half-indexed documents.
    async with sessions.begin() as session:
        document = await session.scalar(
            select(Document)
            .options(undefer(Document.content))
            .where(Document.status == "queued")
            .order_by(Document.added_at)
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        if document is None:
            return False
        try:
            pages = await extract_pages(document.content)
        except (ValueError, TimeoutError):
            document.status = "failed"
            document.message = "Could not read the file. Try a smaller, unlocked PDF."
            return True
        document.page_count = len(pages)
        missing = pages.count("")
        for number, body in enumerate(pages, start=1):
            if body:
                session.add(Page(document_id=document.id, number=number, body=body))
        if missing:
            document.status = "needs_ocr" if missing == len(pages) else "partial"
            document.message = f"No text on {missing} of {len(pages)} pages. OCR may be needed."
        else:
            document.status = "ready"
        return True


async def heartbeat(client):
    while True:
        try:
            await client.set(settings.heartbeat, "1", ex=12)
        except RedisError:
            pass
        await asyncio.sleep(4)


async def main():
    async with redis_client() as client:
        pulse = asyncio.create_task(heartbeat(client))
        try:
            while True:
                try:
                    if not await run_once():
                        await client.brpop(settings.notifications, timeout=3)
                except RedisError:
                    await asyncio.sleep(3)
        finally:
            pulse.cancel()
            await asyncio.gather(pulse, return_exceptions=True)
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
