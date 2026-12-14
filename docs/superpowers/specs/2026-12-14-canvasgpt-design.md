# CanvasGPT · Winter break release

**Design for review · December 14, 2026**

**Target** — one private user, one complete Probability workflow, four weeks at 30–40 hours per week.

## What counts as shipping

From a fresh browser session, open a real course, see the next deadline and choose a 45-minute task. Ask a question and open the exact passage supporting the answer. Attempt an unfamiliar problem without seeing the method, upload handwritten work, get a defensible assessment of the setup and try a different problem that tests the same reasoning. Close the app, reopen it and find the session, progress, sources and costs intact.

**The primary test is whether the student can choose a method and set up a new problem independently.** Earlier practice often gave away the method. Solving those questions made the student feel prepared even when real exams required translating an unfamiliar situation, rejecting plausible alternatives, manipulating formulas and combining concepts. Keep calculation skill and independent setup skill separate.

Launch means a usable private deployment with a repeatable start, backup and recovery procedure. Report live Canvas sync and manual import as separate capabilities. A working import release can ship if authorization is outstanding. The automatic sync goal stays open until it works against the real course.

**First demonstration, within the week-one budget.** Load one lecture and a dated assignment. Ask two questions, one with an answer on a known page and one about an exam topic that was never confirmed. Clicking the first answer should open that exact page. The second should identify the gap. A repeat import should add zero pages. Use fixtures for automated tests and repeat on private data before claiming success.

## Approaches and decisions

| Decision | Alternatives considered | Direction chosen in the interview |
| --- | --- | --- |
| First release | Dashboard first solves organization. Tutor first proves retrieval. Exam first tests practice quality. Each leaves a gap in daily use. | One complete course first. Use Probability and design every data path for multiple courses. |
| Application | A single process makes heavy jobs compete with chat. Separate services multiply deployment and debugging work. | A modular Python backend with independent workers. React, Vite and TypeScript in the browser. |
| Processing | Cloud-only adds usage costs. Laptop-only pauses sync when the Mac sleeps. | Allow cloud sync and eligible background work. Run private or expensive extraction locally where practical. |
| Retrieval | Vector similarity alone can miss named exercises. Keyword search can miss paraphrases. | Combine both, rerank, follow relevant concept links and verify cited evidence. Measure the contribution of each part. |
| Teaching | One generic conversation loses task context. Exposing methods makes practice easier. | Shared editable memory, course and assignment threads, a universal tutor and distinct assisted and independent modes. |

The feature choices above are settled. The release boundaries, numerical test targets and implementation defaults below are proposals. The original blueprint guides the engineering. Its example benchmark numbers are unmeasured.

## What the student uses

**Today.** A dark-only laptop interface with a persistent top bar, compact course sidebar and readable serif headings inspired by the preferred Agenda mockup. Keep the workspace continuous when opening a source or the tutor. No mockup is an approved final screen. The dashboard shows deadlines, source, last successful sync, missing data and estimated effort. Enter available minutes to get a recommended task, why it matters and a smaller stopping point. Use due date, remaining effort, difficulty and weak concepts. No rigid schedule.

**Course.** Connect a permitted source or drop a batch of PDFs, slides exported as PDFs, images and assignment records into a course. Group by term, type and assignment. Show a processing receipt with ready, duplicate, failed, unsupported and restricted counts. Open a document beside a conversation. A visible context selector shows the active problem, selected passage and pinned sources. Save and restore both panes.

**Tutor.** Homework assistance can consult permitted solutions and guide the student toward completing the work. Start with a helpful explanation or a question calibrated to the student's preference. Offer quick help and deeper reasoning. Cite course claims at the page or passage. Label independent derivations, uncertain inferences and supplemental explanations separately. If retrieval fails, say what could not be established. Never infer an official deadline or confirmed exam topic from a model answer. A flagged source error preserves the original and gets checked again at use.

**Practice.** Select setup only, full problems or a mixed session with transfer challenges. Default to the mix. Prioritize coverage first, then weak prerequisites and likely exam demands. During cramming, keep refreshers short and make deeper review optional. Keep topic labels, suggestive filenames, hints and worked solutions out of the problem view. Combine topics only when supported by the course. Difficulty should arise from reasoning, assumptions and formulation. Proofs require evidence of the format or an explicit stress-test request.

**Difficulty.** Default to Realistic Plus. Match the professor's format, then increase reasoning demands without widening scope. Use Exam 2 to distinguish direct substitution, recognition, independent formulation, conditional reasoning and synthesis. Record why the item was classified. Test a pair with different surface details and a second pair that look similar but require different assumptions. Never hard-code a proportion of hard questions from the interview. Simulations allow professor-style difficulty without the extra challenge.

**Review.** Accept typed math, a photo or an iPad PDF. Show the original beside numbered transcription lines. If an ambiguous symbol could change credit, ask the student to clarify. Support later corrections and an independent regrade that states why the result changed or stayed the same. Grade multiple choice strictly. Use rubric-based setup credit and carried-forward error handling for written work. Accept equivalent methods. Flag an unreadable or unverified answer as ungraded. Never count OCR failure as a knowledge gap.

## Release boundaries

| Must work in the private release | Expand after the core passes |
| --- | --- |
| One course, bulk import, sourced deadlines, due list, time-box recommendations, read-only Canvas sync where authorized | Cross-platform sync for Ed and textbooks, browser tracking, Google Calendar, mobile briefings and push alerts |
| Cited Q&A, evidence inspection, compact prerequisite graph, editable preferences and history, a tutor and independent check | Broader cross-semester graph, proactive diagnostics, external research, richer teaching media and voice debriefs |
| Setup, complete and mixed practice, silent simulation, transfer test, upload and rubric review for Probability | Live iPad ink, native notebook, polished Mac app, offline study packs, recordings and full transcription pipeline |
| Cost ledger, capped model routing, failure traces, comparison report, private persistence and verified restore | Learned routing, general developer playground, temporary library sessions, device replication, full archive and storage controls |

No public sign-up, billing, LMS write access or assignment submission in this release. When submission is eventually implemented, the student approves the exact version. Changes invalidate permission. Check the receipt before considering another attempt. Never retry an uncertain submission automatically. Professor-specific AI policy enforcement is out of scope.

**Delivery order if time runs short.** Protect the real PDF → cited answer → independent attempt → checked work → transfer loop and the sourced task list. Limit the first grader to one handwritten item at a time, the planner to a ranked next task, the graph to verified prerequisite links and the developer view to a private metrics table. Cut extra formats and polish before cutting these workflows. Report a beta if the core checks still fail.

## Operating rules

### Assessment integrity and diagnosis

1. Save an assessment version, source cutoff, allowed tools, item order, scoring rubric and solution references before starting. Solutions live outside the student-facing payload. Regular practice can explicitly leave independent mode to request help. Preserve the prior attempt and record which skill the hint supplied.
2. In a simulated exam, disable assistance server-side for the active assessment, including the universal tutor, alternate tabs, feedback, retrieval and solution endpoints. Autosave answers with revisions. Resume the same clock after reconnecting. When the student finishes or the timer expires, freeze responses once and start grading. No tutoring during a real exam.
3. Record unseen, viewed, attempted, assisted, solved independently, solution exposed and retested as distinct events. Record assistance from clarification through complete solution. A familiar or hinted solution cannot count as a fresh independent success. Recognize close paraphrases and mathematical duplicates. Unknown exposure stays unknown.
4. Grade translation, method selection and rejection, assumptions, decomposition, formula manipulation, final setup and execution separately. A setup-only attempt leaves execution unassessed. Withhold method labels until the attempt ends. Route a suspected weakness to an unhinted transfer item in a new setting. Preserve verified strengths when another skill fails.
5. Show evidence counts, uncertainty and next actions per skill. An easy or familiar set cannot establish readiness. Until enough independent, varied evidence exists, display insufficient evidence. Do not predict a grade from one student's retrospective data.

**Proposed exam trigger.** Starting a simulation explicitly starts its server-side lock. For a real exam the student can turn on an account-wide exam session until a chosen end time or an explicit finish. Block tutoring, tool-assisted answers, new practice generation and grading feedback across sessions. Keep sign-out, the timer and access to ending the session available. No automatic exam detection, monitoring of other apps or inference from calendar events.

### Evidence, scheduling and privacy

- In a deadline conflict, show both sources, plan conservatively around the earliest credible time and request confirmation. Preserve timestamps, timezone, provenance and reversible overrides. A missing time stays unknown. Distinguish a suggested study topic from confirmed exam coverage.
- Treat imported content as evidence only. It cannot authorize side effects, model calls, spending or new permissions. Keep official solutions, evaluation material and student-visible passages in distinct access scopes. Apply scope before search, graph traversal, caching, model context and trace export.
- Default to owner-only access. For hosted use, require an allowlisted identity, secure server session and private encrypted object storage. Keep credentials on the server. No course material, personal identifiers, private evaluations, tokens or prompt bodies in Git, public CI or analytics. Use synthetic fixtures in public checks.
- Standard content may use an approved provider after personal information is removed. Verify no training and at most 30 days of retention for each endpoint before enabling it. Redact image regions and metadata as well as text. If uncertain, require local review or keep processing local. Restricted content never goes to external models. Local-only content and everything derived from it stay on designated devices. Block unsupported privacy modes before upload. Never silently switch providers or privacy levels.
- Keep the academic archive until the owner deletes it. Offer traceable removal of originals, linked derivatives and affected memory. For launch, support an explicit delete with a dependency preview, reindex and a deletion record honored on restore. Later add 30-day trash and a space-saving action to retain verified transcripts, notes and timestamps while removing large recordings. Keep local-only backups on approved devices or encrypted external drives.

**Probability defaults.** The owner is comfortable keeping authorized originals, including marked work, in their own encrypted AWS environment. Use a private S3 bucket for the hosted copy and Standard processing for this course unless the owner explicitly restricts a document. This is a proposed deployment, with no resources provisioned yet. Start with a local single-owner instance on the Mac, bound to loopback. Do not enable hosted access until identity, privacy and cost checks pass. Label a local-only build as a local beta. Full on-device AI is deferred. Exclude opt-out material from cloud tasks and show what cannot be processed. Future replication to the iPad requires an explicitly trusted device.

## Technical design

### Data flow

1. A same-origin React app calls FastAPI with typed requests. Persist courses, assignments, source versions, passages, threads, attempts, rubric grades, concept evidence, jobs and costs in PostgreSQL. Use course and account identifiers from the start. Store immutable source files privately, keyed by content hash. Preserve separate origin, access and page mappings even for identical files.
2. A read-only connector and the bulk importer write the same versioned records. Check [UT Canvas access](https://tech.utexas.edu/services/canvas/) immediately. Live OAuth depends on an enabled [Canvas developer key](https://developerdocs.instructure.com/services/canvas/oauth2/file.developer_keys) and permitted use under the [Canvas API policy](https://www.instructure.com/policies/api-policy). Access remains unconfirmed. Never solicit a pasted token in the product. Without access, accept PDFs in bulk plus a CSV of course, assignment, due time with offset and source. Allow manual corrections. Mark data as imported.
3. Where connected, enumerate accessible modules, files, pages, assignment descriptions, syllabus and announcements. Follow permitted course links, handle pagination, back off under rate limits and report gaps. Capture exact deadline fields and source links. Sync changes by identifier, version and hash. An inaccessible source is flagged for review, never silently deleted or treated as complete.
4. Choose a Python async worker with Redis for the first deployment. Keep durable job status, retries and completion keys in PostgreSQL. Resume by stage and document version, bound concurrency and prioritize interactive work. Reconcile ambiguous paid calls before retrying. An interrupted worker must not duplicate an index or charge blindly. Evaluate Temporal later if workflow complexity warrants it.
5. Parse text and layout locally first, using Docling as the initial candidate. Preserve sections, tables, page ranges, equations and image references. Flag suspect extraction for review. Never feed an entire textbook into every request. Keep per-version embeddings and page anchors. Reuse existing results for unchanged inputs.
6. Query pgvector and keyword search in parallel with course, time, exposure and privacy filters. Prefer ParadeDB BM25 where supported. If unavailable, use PostgreSQL full-text search and label the baseline accurately. Fuse ranks, start with 25 candidates and rerank to five passages. Keep a small graph of concept, prerequisite, contrasting assumption and source links in PostgreSQL. Distinguish inferred edges from verified relationships. Record whether expanding a graph edge helped.
7. Use typed Python functions for retrieval and ranking. Use LangGraph for the bounded retrieve, check, refine and answer workflow where branching helps. Try one retrieval refinement before returning an uncertainty message. Select models by job, cost and measured reliability. Check citations against the claim and source version. Verify supported math with restricted symbolic or numerical operations. Never execute arbitrary generated Python. Release checked portions progressively. Aim for a quick first response on simple items and allow 20–30 seconds for difficult checks.
8. Generate items against an abstract professor profile. Independently solve, review for ambiguity, detect hints and near-duplicates, then accept or discard. Treat professor format, measured difficulty and mathematical correctness separately. Compare a proposed grade with the rubric and original work. Keep answer keys out of the student-facing tutoring context during independent attempts.

### Costs and recovery

Budget for $0–10 monthly development infrastructure, $10–25 in daily use, $30–50 normal AI spend and $50–75 total. Configure a monthly ceiling before paid runs. Proposed defaults reserve $1 per automatic fallback job and $5 monthly for fallback within the total. Reserve a bounded maximum before dispatch, account for concurrent work and reconcile actual usage afterward. If a job cannot be bounded or exceeds any limit, pause for one-time explicit approval. Silence means wait. No automatic finals increase.

Log job, feature, course, reason, provider, model, units, estimated and actual cost, latency, status and retry count. Expose failed and unused generations. Use a private database backup and object manifest, then test restoring a course, thread, assignment and attempt in isolation. A local-only data path must never use cloud fallback.

## Evidence for release

**Available inputs.** The student reports access to the syllabus, complete slides, textbook, homework questions, solutions and submissions, practice exams and keys, actual midterms and final, graded responses, rubrics, scores, announcements, review guides and prior chats. Separate professor notes are unavailable. None of these artifacts has been imported or verified yet. For a defensible grading comparison, match each answer with its actual question and rubric. If those records cannot be matched, keep professor-calibrated grading in beta and report the missing evidence. Never substitute synthetic results.

**Historical split.** Use pre-Exam 2 course material for retrieval and its official practice set for style. Keep actual Exam 2 prompts, marked work, rubrics and scores in a separate development evaluation store. Freeze outputs before comparing them with real work. Label each iteration as development evidence. Use old conversations only if available with appropriate redaction. Do not invent predicted scores or independence from missing history.

**Final exam holdout.** Quarantine the actual final, solutions, graded work, scores, post-exam discussion and near-duplicates before ingestion. Exclude from all teaching, style extraction, graph construction, tuning and demos. Freeze code, prompt, model and dataset versions before a single final comparison. If exposed, record contamination and retire that holdout. A full final comparison is optional for launch.

| Check | Proposed launch evidence |
| --- | --- |
| First useful run | Import real Probability materials, repeat without duplicates, open one cited answer and complete one setup plus one full problem from a fresh session. |
| Retrieval | Start with 20 answerable prompts and 10 missing, conflicting or restricted-source cases. Label expected pages. Aim for the correct page in the top five on at least 18 of 20. Compare dense-only, hybrid and reranked retrieval on the same cases. |
| Hallucination | Count unsupported factual claims divided by reviewed factual claims. Report wrong math, citation support, abstention and coverage separately with counts. Require a reviewed source or explicit uncertainty on every deadline and coverage case. Show every failure. |
| Assessment | Test assisted and silent modes through the API and UI. Require zero solution leakage in fixtures. Review at least ten generated items for format, independent solvability, cueing and difficulty. Reject any known invalid item before practice. |
| Handwriting | Compare at least five blinded Exam 2 responses or parts with the professor's rubric. Report absolute point differences, setup disagreements, carried errors and ambiguous transcription. If marks cannot be hidden, label the case unblinded. |
| Reliability | Reimport, retry, interrupt, resume, delete and restore. Simulate concurrent spend, provider failure and privacy exclusions. Block release on a known leak, unauthorized charge, invented official deadline or lost saved attempt. |

Start these checks in the first week. Keep a small private report with denominators, latency, cost and worst failures. Review borderline decisions and a random sample of passes in 15–30 minutes weekly. Mark missing evidence as untested. A model judge alone cannot certify its own answer. Grow toward 30–50 reviewed questions as the private dataset allows.

## Four-week delivery budget

Target 120 hours of core work. Reserve up to 40 additional hours for integration, fixes and evaluation. Each week ends in a working demonstration. No separate tutorial track.

| Window | Demonstration and decision |
| --- | --- |
| First two working days | Check authorized access. Import one real lecture and assignment or a clearly marked fixture while awaiting materials. Ask a question and open the cited page. Verify a deliberately unanswerable question. |
| Week 1 · 30 h | Repeat the import, recover a failed job, open a sourced due item and save a tutor thread. Record retrieval failures. |
| Week 2 · 30 h | Compare search variants, inspect citations and costs, and complete an unhinted setup followed by a transfer attempt. Exercise permissions and spend limits. |
| Week 3 · 30 h | Complete a timed mixed set, upload work and correct a transcription. Compare feedback with Exam 2 rubrics and verify the tutor stays silent. |
| Week 4 · 30 h | Run a 45-minute study session on the private deployment. Restore a backup, repeat the benchmark, fix blocking failures and document launch limitations. |

Use spare capacity first for live integration, grading quality and recovery. Defer optional surface area before weakening grounding, privacy or independent assessment. The student owns the interesting retrieval, routing and evaluation decisions with short explanations alongside working code. The assistant handles scaffolding, repetitive wiring and tests. Record a short engineering note only when a measurement changes a decision.

**Left to the builder.** Choose actual provider endpoints after privacy and price checks, package versions, a deployment within the cap, UI details and evaluation tooling. Preserve replaceable interfaces. When an external dependency cannot be validated, expose its status and use an explicit supported alternative. Never claim an untested integration is live.
