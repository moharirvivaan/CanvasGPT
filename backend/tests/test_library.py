from io import BytesIO

from reportlab.pdfgen.canvas import Canvas

from canvasgpt.config import settings
from canvasgpt.db import Course, sessions


def pdf(*pages):
    stream = BytesIO()
    writer = Canvas(stream, invariant=True)
    for page in pages:
        if page:
            writer.drawString(100, 600, page)
        writer.showPage()
    writer.save()
    return stream.getvalue()


def upload(client, content, course=1, name="lecture.pdf"):
    return client.post(
        f"/api/courses/{course}/documents",
        headers={"X-CanvasGPT": "library"},
        files={"file": (name, content, "application/pdf")},
    )


async def new_course():
    async with sessions.begin() as session:
        course = Course(name="Other course")
        session.add(course)
        await session.flush()
        return course.id


def test_independent_courses_and_recovery(client):
    content = pdf("Sample space", "Conditional probability")
    first = upload(client, content)
    assert first.status_code == 201
    doc = first.json()
    assert doc["status"] == "queued" and not doc["duplicate"]
    other_course = client.portal.call(new_course)
    again = upload(client, content, name="copy.pdf").json()
    assert again["duplicate"] and again["id"] == doc["id"]
    assert again["names"] == ["lecture.pdf", "copy.pdf"]
    assert upload(client, content, other_course).json()["id"] != doc["id"]
    from canvasgpt.worker import run_once

    client.portal.call(client.app.state.redis.delete, settings.notifications)
    assert client.portal.call(run_once)
    assert client.portal.call(run_once)
    assert not client.portal.call(run_once)
    hits = client.get("/api/courses/1/search", params={"q": "CONDITIONAL"}).json()
    assert len(hits) == 1
    assert hits[0]["page"] == 2 and hits[0]["document_id"] == doc["id"]
    assert client.get("/api/courses/1/search", params={"q": "%_"}).json() == []
    assert client.get(f"/api/documents/{doc['id']}/file").content == content


def test_bad_input_and_missing_pages(client):
    assert upload(client, b"not a pdf").status_code == 415
    assert upload(client, pdf("missing"), 9999).status_code == 404
    assert (
        client.post("/api/courses/1/documents", files={"file": ("x.pdf", pdf("x"))}).status_code
        == 403
    )
    for content, expected in [
        (pdf("", "variance"), "partial"),
        (pdf(""), "needs_ocr"),
        (b"%PDF-broken", "failed"),
    ]:
        doc = upload(client, content).json()
        from canvasgpt.worker import run_once

        assert client.portal.call(run_once)
        result = next(
            d for d in client.get("/api/courses/1/documents").json() if d["id"] == doc["id"]
        )
        assert result["status"] == expected and result["message"]
    assert client.get("/api/courses/1/search?q=variance").json()[0]["page"] == 2


def test_broken_font_does_not_block_following_import(client):
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, NameObject

    from canvasgpt.worker import run_once

    # Broken font map from an otherwise valid page. Some exporters can
    # leave a dangling UTF-16 surrogate in text decoded by PDF readers.
    writer = PdfWriter(clone_from=BytesIO(pdf("A")))
    cmap = DecodedStreamObject()
    cmap.set_data(b"1 beginbfchar\n<41> <D800>\nendbfchar\n")
    font = writer.pages[0]["/Resources"]["/Font"]["/F1"]
    font[NameObject("/ToUnicode")] = writer._add_object(cmap)
    data = BytesIO()
    writer.write(data)
    bad = upload(client, data.getvalue()).json()["id"]
    good = upload(client, pdf("Binomial theorem")).json()["id"]

    assert client.portal.call(run_once)
    assert client.portal.call(run_once)
    results = {d["id"]: d["status"] for d in client.get("/api/courses/1/documents").json()}
    assert results[bad] == "failed"
    assert results[good] == "ready"
