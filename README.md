# CanvasGPT

A private academic workspace for managing coursework and practicing unfamiliar exam questions. The first working feature is a local Probability library. Import text PDFs, search their pages, and open the original at a result.

[Development stages and acceptance checks](docs/superpowers/plans/2026-12-14-canvasgpt.md) · [Design and release criteria](docs/superpowers/specs/2026-12-14-canvasgpt-design.md)

## Run on your Mac

Install Git, Make, Node 22.12+ with npm, Python 3.12–3.14, uv and Docker Compose. Start Docker Desktop. From the repository root run the following commands.

```sh
make setup
make dev
```

Open [CanvasGPT](http://127.0.0.1:5173) and check **Local workspace** for four online services. The setup uses default local ports and needs no Canvas credentials, model keys or AWS account. If either database port is occupied, copy `.env.example` to `.env` and change the relevant port before setup. Choose the database password before creating the volume.

1. Drop one or more trusted PDFs into **Probability** or select **Import PDFs**. Each file can be up to 25 MiB, 1,500 pages and eight million extracted characters.
2. Watch **Imports** for results. A PDF with missing text will be marked partial or in need of OCR. Try a text-based PDF first.
3. Press **/** in the library, type a phrase and click a matching page. The browser's PDF viewer determines whether it honors the page fragment. Reimporting identical bytes in the same course keeps one document.
4. Stop the web server, API and worker with Ctrl+C in the development terminal. Run `make down` to stop the two containers. The PostgreSQL volume persists. Run `make dev` to return.

## Development commands

| Command | Purpose |
| --- | --- |
| `make setup` | Install locked Python and web dependencies, start infrastructure and migrate the database. |
| `make dev` | Start dependencies, apply pending migrations and run Vite, FastAPI and the worker. Restart to pick up worker changes. |
| `make status` | Show container status and [API health](http://127.0.0.1:8000/api/health) while the app runs. |
| `make test` | Check schema drift, lint, formatting, integration tests, UI tests, TypeScript and the production build. |
| `make down` | Stop Compose while retaining stored documents. |

The tests create and remove a temporary database and use separate Redis keys. They exercise a generated PDF through a real HTTP server and worker. CI runs the same commands using synthetic data. The backend uses the Python environment in `backend/.venv`. API routes are visible in [local API docs](http://127.0.0.1:8000/docs).

## How the pieces fit

- **web/** uses React, Vite, TypeScript and TanStack Query. Vite on port 5173 forwards `/api` to FastAPI on port 8000.
- **backend/canvasgpt/** contains the API, models, library and worker. The API hashes the PDF, commits the original and queued state, and sends a wakeup to Redis on port 56379.
- **backend/migrations/** creates the course, document and page tables and enables pgvector in PostgreSQL on port 55432. For this local build the PDF bytes live in PostgreSQL alongside metadata.
- **Worker** claims a database row, extracts text in a short-lived subprocess and commits the pages and status together. Polling recovers missing notifications. A crash releases the database lock for another attempt.

## Boundaries of this build

Only run this development stack on a trusted machine. It binds to loopback, has no account authentication and uses development credentials. Other local processes can access it. Keep private files outside the repository and never expose these ports publicly. Retain originals separately. The local library is persistent and does not yet have per-file deletion or backups.

Search currently matches literal text. OCR, verified math extraction, embeddings, tutor responses, grading, the planner and authorized live Canvas synchronization are subsequent milestones. Keep the final exam and its derivatives out of this development library. No documents are sent to an external AI service.
