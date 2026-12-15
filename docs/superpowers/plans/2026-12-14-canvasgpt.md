# CanvasGPT Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans or superpowers:subagent-driven-development for each task. Check a box only when its evidence exists.

**Goal** — Ship a private Probability tutor and assignment manager that tests independent problem formulation within four weeks of focused work.

**Architecture** — A React client uses a same-origin FastAPI API. PostgreSQL owns durable state and pgvector indexes. Redis wakes independent Python workers, which recover from PostgreSQL. Add external services behind replaceable interfaces only where they improve the course workflow.

**Tech stack** — TypeScript, Vite, React, TanStack Query, Python 3.12+, uv, FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL, pgvector, Redis, Docker Compose, pytest. Later stages introduce layout parsing, reranking, LangGraph, restricted symbolic verification, trace evaluation and private AWS storage.

**Spec** — [Approved product design and proposed release criteria](../specs/2026-12-14-canvasgpt-design.md). Read both before implementing. This plan separates the current repository setup from subsequent product milestones.

## Global constraints

- Private, single-owner, laptop-first, dark-only experience. Default to loopback until authenticated hosting passes review. Keep real course data, evaluations and secrets out of Git and public CI.
- Use Probability first. Every source, job, grade and conversation belongs to a course. The actual final and related responses, keys, grades and derivatives stay out of ingestion, training and demos. Use Exam 2 for development only.
- Privacy restrictions propagate to every derivative. No external model processing without verified no-training terms, at most 30 days of retention and removal of personal data. Local-only means no cloud fallback.
- Development infrastructure $0–10/month. Daily infrastructure $10–25 and AI $30–50, combined $50–75. Reserve a bounded maximum and get explicit one-time approval before exceeding any cap. No paid calls in the foundation.
- Budget 30–40 h/week for four weeks. Plan around 120 hours, retain up to 40 hours for integration and defects. Build, test, evaluate and record decisions in context. No tutorial days.
- No silent assignment submission, inferred official deadlines, assistant help during an active simulated or declared real exam, or mastery claims based solely on assisted practice.

## Review focus

1. Identical PDF content under different names or in different courses must deduplicate within the right scope and retain source attribution.
2. A worker may disappear after accepting a job. Pending work must survive without double indexing or paying twice.
3. Scanned, corrupt and mixed PDFs must reveal missing text and preserve original page numbers.
4. A cached answer or alternate tab must never bypass an exam lock, privacy boundary or held-out assessment restriction.
5. A stale date, conflicting timezone or exhausted budget must produce a visible decision instead of a silent guess or spend.

---

## Delivery sequence

| Window | Working demonstration | Why this comes here |
| --- | --- | --- |
| Foundation · first session | Start the stack, add an actual PDF, search and reopen a page | Proves the browser, API, storage, worker and queue agree. |
| Days 1–2 | Ask one supported question and one unsupported question about one lecture and assignment | Exposes retrieval and hallucination failures before UI expansion. |
| Week 1 | Refresh source data, show a real sourced deadline and resume a tutor thread | Eliminates repeated file handling and lost context. |
| Week 2 | Compare retrieval approaches, inspect evidence and try a new problem without cues | Checks if better engineering produces better answers. |
| Week 3 | Finish a silent mock exam and review photographed math against Exam 2 rubrics | Tests the original false-confidence problem. |
| Week 4 | Run a 45-minute session, restore data, review costs and launch privately | Demonstrates daily usefulness and safe operation. |

The first-session tasks below are executable now. Each later milestone is a separate deliverable with its own checks. At each boundary run the existing suite, add the named regression before implementing, demonstrate the behavior and commit only that milestone. A working manual import does not verify live Canvas sync.

## Foundation · current implementation

### Task 1 · Reproducible services and API

**Files** — compose.yaml, .env.example, .gitignore, backend/pyproject.toml, backend/uv.lock, backend/alembic.ini, backend/migrations/{env.py,versions/0001_library.py}, backend/canvasgpt/{__init__,config,db,api}.py, backend/tests/test_api.py.

**Interfaces** — Docker supplies loopback PostgreSQL and Redis. GET /api/health returns database, vector extension, Redis and worker states without exposing secrets. GET /api/courses returns a persistent list of courses starting with Probability.

- [x] Write a failing health and seeded course test. Assert that stack failures are visible and the schema contains the vector extension.
- [x] Run the test before implementation and confirm the missing package or API.
- [x] Pin dependencies, configure development ports, create Alembic schema and health probes. Keep process startup and database migration separate.
- [x] Start dependencies, run migrations twice, run the test and verify the same single course.
- [x] Commit the infrastructure and API paths.

### Task 2 · Course-scoped PDF processing

**Files** — backend/canvasgpt/{library,worker}.py, backend/canvasgpt/api.py, backend/tests/test_library.py, backend/tests/conftest.py.

**Interfaces** — POST /api/courses/{course_id}/documents with multipart file returns document metadata. GET on the collection lists processing status. GET /api/courses/{course_id}/search?q=term returns page hits. GET /api/documents/{document_id}/file serves the original PDF. Worker run_once() processes at most one pending document.

- [ ] Test a generated multipage PDF. Assert duplicate bytes in one course share one document, a second course remains separate, page 2 matches the query and retrieval opens the original bytes.
- [ ] Test invalid input, a page without text, worker recovery after loss of a queue notification and a duplicate worker pass.
- [ ] Run the failing tests before implementing persistence, extraction or search.
- [ ] Save originals privately, persist the pending row before the Redis notification, lock pending jobs in Postgres and commit pages and terminal state together. Preserve blank page positions. Restrict search to the course.
- [ ] Run pytest and verify the real worker completes a synthetic import through HTTP.
- [ ] Commit the import and worker paths.

### Task 3 · Browser library and repeatable development

**Files** — web/{package.json,package-lock.json,index.html,tsconfig.json,vite.config.ts}, web/src/{main.tsx,api.ts,App.tsx,styles.css}, web/src/App.test.tsx, Makefile, README.md, scripts/dev.sh, .github/workflows/ci.yml.

**Interfaces** — npm run build type-checks and builds the web client. make setup installs locked dependencies and migrates. make dev runs API, worker and Vite. make test runs isolated checks.

- [ ] Test an empty library, queued and failed imports, duplicate feedback and opening a page hit. Confirm failure without the client.
- [ ] Add dark library, course context, PDF selection, upload state and document search through the same-origin /api proxy. Provide accessible errors and empty states.
- [ ] Add local setup, status, shutdown and verification commands with lockfiles and synthetic-only CI.
- [ ] Exercise the interface in a browser. Run the clean build, type checks, frontend and backend suites. Confirm no private files are tracked.
- [ ] Commit the client and tooling. Track limitations explicitly.

## Week 1 · Course data and a trustworthy answer

### Task 4 · Course connection and assignments

**Files** — backend/canvasgpt/sources/{canvas,bulk,sync}.py, backend/canvasgpt/assignments.py, web/src/assignments/, backend/tests/test_sources.py.

- [ ] Test pagination, inaccessible files, changed content, a duplicate module link and a daylight-saving conflict. Expect a single active version, visible gaps and both conflicting dates.
- [ ] Check UT authorization first. Use permitted read-only OAuth when available. Enumerate modules, files, linked pages, syllabus, announcements and assignments with bounded retries, incremental checkpoints and rate-aware backoff. Otherwise use PDF batches and CSV course, assignment, due time with offset and source. Label the active path.
- [ ] Persist source versions and aliases, document type, assessment partition, privacy level, provenance and retrieval cutoff. Preserve overrides and originals. Keep unknown dates unknown. Plan around the earlier credible date until corrected.
- [ ] Run pytest tests/test_sources.py from backend. Demonstrate a sourced due item, reversible date edit, repeat sync and a failed fetch that leaves the previous version visible.

### Task 5 · First cited answer and cost controls

**Files** — backend/canvasgpt/{evidence,providers,budget,tutor}.py, web/src/tutor/, backend/tests/test_grounding.py, backend/tests/test_budget.py.

- [ ] Use deterministic fixtures to require the expected lecture page, abstention on an unknown exam topic, denial of a restricted provider and no double reservation under concurrency.
- [ ] Add POST /api/courses/{course_id}/questions returning checked text, claim-level source version and page, uncertainty and run ID. Begin with matching passages and one approved model. Validate support before display. Label derivations and distinguish official evidence from supplements.
- [ ] Gate every paid run before dispatch. Reserve upper bounds, reconcile actuals and expose per-feature cost and reason. Default to $1 per fallback job within a $5 monthly fallback allowance. Require explicit approval to exceed. Do not retry an ambiguous paid call.
- [ ] Save scoped threads, highlighted passages, teaching preferences and an inspectable context list. Permit concise homework help and guided follow-ups. Render math and open the exact source page.
- [ ] Run pytest tests/test_grounding.py tests/test_budget.py and repeat with authorized material. Label mocked results separately from live model results.

## Week 2 · Retrieval, tutoring and measurement

### Task 6 · Hybrid retrieval and academic memory

**Files** — backend/canvasgpt/retrieval/{parse,rank,graph}.py, backend/canvasgpt/{memory,router}.py, backend/tests/test_retrieval.py, web/src/context/.

- [ ] Pin tests for a named theorem, paraphrase, incorrect OCR symbol, unrelated course, deleted memory and a held-out near-duplicate. Assert exclusion before search and before generation.
- [ ] Add layout extraction, hierarchical page chunks, formula flags, embeddings and PostgreSQL vector search. Use BM25 when supported and label the built-in text fallback. Fuse ranks and initially rerank 25 candidates to five. Compare with single-method retrieval.
- [ ] Add source-backed prerequisite and contrast edges, editable cross-course memory and one bounded retrieval refinement. Vary context by assignment, concept evidence, assistance and source permission.
- [ ] Route by task, verified quality, latency and cost. Use LangGraph where a retry or independent check changes the route. Keep deterministic facts in SQL and use restricted symbolic operations for math. Stream checked portions only.
- [ ] Run pytest tests/test_retrieval.py. Inspect passage attribution, concept links and retrieval cost for a single real question.

### Task 7 · Private benchmark and developer view

**Files** — backend/evals/{replay,metrics,report}.py, backend/tests/test_metrics.py, web/src/experiments/.

- [ ] Test Recall@5, unsupported-claim rate, citation correctness, abstention and unassessed items on a hand-scored fixture. Check counts and denominators.
- [ ] Partition pre-Exam 2 evidence from marked evaluation data. Quarantine the final and all derivatives. Freeze prompt, data and model versions. Compare prior conversations only where dated evidence exists.
- [ ] Run 20 answerable and 10 missing, conflicting or restricted cases. Aim for the expected page on at least 18/20. Compare dense, hybrid, reranked and graph variants. Report math errors, support, latency and spend separately.
- [ ] Display private traces, disagreements and per-feature costs. Schedule a 15–30 minute weekly review of failures and sampled passes. Public CI uses synthetic fixtures only.

## Week 3 · Independent practice and grading

### Task 8 · Generation and exam isolation

**Files** — backend/canvasgpt/assessment/{generate,session,exposure}.py, web/src/practice/, backend/tests/test_exam.py.

- [ ] Test unseen, viewed, attempted, assisted, solved, exposed and retested states. Confirm a cached response, second tab and alternate API cannot reveal help during an active exam.
- [ ] Generate setup, full and mixed transfer sets. Default to Realistic Plus. Preserve professor format while hiding method cues and requiring translation, assumption checks and formula manipulation. Offer simulation, stress and weakness modes. Independently solve and reject ambiguous or copied items.
- [ ] Reserve authentic questions with a reversible student override. Prevent answer leakage at the API. Preserve hint history when exiting independent practice. Autosave revisions, resume timers and freeze submissions exactly once. Enforce silent simulations and explicit real-exam lock.
- [ ] Run pytest tests/test_exam.py. Manually review ten generated problems, including a similar-looking pair with different required methods, and complete a silent simulation.

### Task 9 · Handwritten work and calibrated feedback

**Files** — backend/canvasgpt/assessment/{transcribe,grade,mastery}.py, web/src/review/, backend/tests/test_grading.py.

- [ ] Test ambiguous handwriting, equivalent solutions, strict MCQ, carried error, a challenge with no new evidence and a setup-only answer. Expect execution to remain unassessed.
- [ ] Accept photos, PDFs and typed math. Align original lines and editable transcription. Ask about score-changing ambiguity. Independently compare reasoning and rubric, preserve regrades and distinguish calculation from setup credit.
- [ ] Use unhinted transfer and retention evidence for mastery. Target prerequisite weaknesses and give brief refreshers in cram mode. Show missing evidence, never extrapolate a score from one student.
- [ ] Run pytest tests/test_grading.py. Compare at least five blinded Exam 2 responses or parts against real marks. Disclose visible marks or missing references and keep unsupported grading claims in beta.

## Week 4 · Ship and evaluate daily use

### Task 10 · Today, privacy and launch

**Files** — backend/canvasgpt/{planning,identity,retention}.py, web/src/today/, ops/{deploy,restore}.md, backend/tests/test_launch.py.

- [ ] Test a 45-minute window, stale deadline, revoked session, deleted source, blocked provider and restoration without resurrecting deletions.
- [ ] Rank upcoming work using available time, deadlines, difficulty, estimates and weaknesses. Show the reason and a stopping point. Keep source links and conflict resolution next to the task.
- [ ] Deploy privately only after checking identity, cloud cost and privacy. Use allowlisted access, encrypted originals, protected credentials, backup manifests and deletion propagation. Test an isolated restore and owner sign-in. Defer hosted access if checks fail.
- [ ] Run the complete suite and a real 45-minute session. Reopen the course, thread and graded attempt. Check launch blockers in the design. Publish a private launch report listing measured results, coverage gaps and recurring cost.

## Subsequent releases · preserve the full product direction

| Stage | Build and reason | Proof before expanding |
| --- | --- | --- |
| 11 · Integrations | Allowlisted extension for Ed, textbooks, Gradescope and Panopto. Add Google Calendar, study time, adjustable estimates, briefing and urgent mobile alerts to close gaps outside Canvas. | Two conflicting dates preserve sources and earlier plan. Disallowed sites produce zero records. Submitted work requires version-bound approval and receipt reconciliation. |
| 12 · Device workflows | Mac worker, native shell, offline study downloads, iPad ink, permitted lecture capture, timed transcript citations, voice debriefs and explicit supplemental research. Reduce repeat processing and friction. | Pause under memory pressure, resume after sleep, sync drawings and retain transcript anchors after removing audio. |
| 13 · Ownership and archive | Passkeys, temporary phone-approved guest sessions, trusted-device replication, encrypted external backup, granular deletion and semester rollover. Keep history under student control. | Guest expires automatically. Local-only derivatives stay off-cloud. Restore test respects deletions. A new course can reuse relevant prerequisites. |
| 14 · Advanced evaluation | Expand to a model playground, learned routing, proactive diagnostics, cross-semester knowledge visualization and readiness calibration. Preserve quality while reducing cost. | Compare blind runs and actual exam outcomes over time. Require measured benefit before changing defaults. Reserve the final for a frozen evaluation and retire it after exposure. |
