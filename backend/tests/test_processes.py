"""A real server and worker share only the disposable database and Redis."""

import os
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from io import BytesIO

import httpx
from reportlab.pdfgen.canvas import Canvas

from canvasgpt.config import settings


@contextmanager
def service(*args):
    env = {**os.environ, "CANVASGPT_DATABASE": settings.canvasgpt_database}
    process = subprocess.Popen([sys.executable, "-m", *args], env=env)
    try:
        yield
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def test_worker_reads_uploaded_pdf_over_http():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    pdf = BytesIO()
    writer = Canvas(pdf)
    writer.drawString(100, 600, "Independent trials")
    writer.save()
    with (
        service("uvicorn", "canvasgpt.api:app", "--port", str(port)),
        service("canvasgpt.worker"),
        httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False) as client,
    ):
        for _ in range(80):
            try:
                if all(client.get("/api/health").json().values()):
                    break
            except httpx.ConnectError:
                pass
            time.sleep(0.15)
        else:
            raise AssertionError("API or worker never ready")
        response = client.post(
            "/api/courses/1/documents",
            files={"file": ("new.pdf", pdf.getvalue())},
            headers={"X-CanvasGPT": "library"},
        )
        assert response.status_code == 201
        for _ in range(50):
            hits = client.get("/api/courses/1/search?q=independent").json()
            if hits:
                break
            time.sleep(0.1)
        assert hits[0]["document_id"] == response.json()["id"]
        assert hits[0]["page"] == 1
