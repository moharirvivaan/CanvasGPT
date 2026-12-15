"""One short-lived parser subprocess per local PDF. Only page text goes to stdout."""

import io
import json
import sys

from pypdf import PdfReader


def extract(data: bytes) -> list[str]:
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted:
        raise ValueError("locked")
    if not 0 < len(reader.pages) <= 1500:
        raise ValueError("page count")
    pages = []
    size = 0
    for page in reader.pages:
        text = " ".join((page.extract_text() or "").replace("\x00", "").split())
        # A malformed font can yield lone surrogates. Reject the document
        # in the parser before the database transaction tries to store it.
        text.encode("utf-8")
        size += len(text)
        if size > 8_000_000:
            raise ValueError("text size")
        pages.append(text)
    return pages


if __name__ == "__main__":
    json.dump(extract(sys.stdin.buffer.read()), sys.stdout)
