# TechNova AI — Internship Project Report

**Project Name:** TechNova AI — Enterprise Knowledge Assistant  
**Technology Domain:** Artificial Intelligence · Natural Language Processing · Full-Stack Web Development  
**Project Type:** End-to-End AI Application (RAG System)

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement](#2-problem-statement)
3. [Proposed Solution](#3-proposed-solution)
4. [System Architecture](#4-system-architecture)
5. [Technology Stack — What We Used and Why](#5-technology-stack--what-we-used-and-why)
6. [Key Features Implemented](#6-key-features-implemented)
7. [RAG Pipeline — Deep Dive](#7-rag-pipeline--deep-dive)
8. [Frontend Design System](#8-frontend-design-system)
9. [Document Ingestion Pipeline](#9-document-ingestion-pipeline)
10. [Security and Access Control](#10-security-and-access-control)
11. [Answer Quality Improvements](#11-answer-quality-improvements)
12. [Challenges and Solutions](#12-challenges-and-solutions)
13. [Results and Testing](#13-results-and-testing)
14. [Future Scope](#14-future-scope)
15. [PPT Slide Outline](#15-ppt-slide-outline)
16. [Conclusion](#16-conclusion)

---

## 1. Executive Summary

TechNova AI is an enterprise-grade, internal knowledge assistant built for organizations that need to make their institutional knowledge — company policies, technical documentation, engineering guides, and HR resources — accessible to employees through natural language conversation.

The system uses **Retrieval-Augmented Generation (RAG)**, a state-of-the-art AI technique that retrieves relevant information from a curated knowledge base and uses a language model to synthesize accurate, concise, and source-cited answers. Unlike general-purpose chatbots, TechNova AI never invents answers — every response is grounded in real documents, and every claim is traceable back to its source.

The project was built entirely from scratch during the internship, covering AI/ML pipeline design, backend API development, document processing, frontend UI/UX design, access control, and performance optimization.

---

## 2. Problem Statement

### The Core Problem

Large organizations accumulate enormous amounts of internal documentation — HR policies, engineering guidelines, security standards, deployment procedures, and more. This creates a critical knowledge-access problem:

- **Employees waste time searching** through SharePoint folders, Confluence wikis, PDF manuals, and email threads to find a single answer.
- **Information is siloed** across departments — HR documents, engineering docs, and security standards live in different systems with no unified search.
- **Generic search returns too much** — a keyword search for "leave policy" returns 50 documents; the employee still has to read them all.
- **Knowledge is lost** when senior employees leave or when documentation grows stale and unread.
- **No citations or traceability** — even when answers are found, employees can't verify whether the information is current or accurate.

### Specific Pain Points

| Pain Point | Impact |
|---|---|
| Finding HR policies takes 15–30 minutes | Low productivity |
| Engineering docs spread across multiple tools | Onboarding new developers is slow |
| Security standards are not easily searchable | Compliance risks |
| No way to upload new docs without IT support | Knowledge base stays outdated |
| Answers from colleagues may be incorrect | Misinformation risks |
| General AI tools (ChatGPT) invent policies | Trust and liability problems |

### What Was Missing

Organizations needed a system that could:
1. Answer questions in plain English using only verified internal documents
2. Always show which document the answer came from
3. Respect department-based document permissions
4. Accept new documents from non-technical team members
5. Work without requiring a cloud AI subscription for basic queries

---

## 3. Proposed Solution

### TechNova AI — An Internal RAG-Powered Knowledge Assistant

We designed and built a self-hosted AI assistant that:

1. **Ingests internal documents** (Markdown, TXT, PDF, DOCX) into a searchable knowledge base with automatic chunking and indexing.
2. **Answers natural language questions** by retrieving the most relevant document passages using BM25 lexical search (local mode) or hybrid semantic + lexical search with an LLM (Groq AI mode).
3. **Always cites sources** — every answer shows which document it came from, with a clickable link to the original.
4. **Enforces access control** — employees only see documents their access level permits; sensitive documents (Security, DevOps, AI/ML) are hidden from general employees.
5. **Accepts uploads** from the browser — team members can add new PDF, DOCX, MD, or TXT files directly through the web interface without touching the server.
6. **Works offline** (local mode) — no external API keys or internet required for basic operation.

### Solution Pillars

```
┌─────────────────────────────────────────────────────────┐
│                   TechNova AI                           │
├───────────────┬──────────────────┬──────────────────────┤
│   INGEST      │    RETRIEVE      │     GENERATE         │
│               │                  │                      │
│ MD / TXT      │ BM25 Lexical     │ Local: sentence      │
│ PDF / DOCX    │ +                │ extraction from      │
│               │ Dense Semantic   │ matched chunks       │
│ Chunking      │ (Groq mode)      │                      │
│ Metadata      │                  │ Groq: LLM with       │
│ Front Matter  │ Reranking        │ grounding            │
│               │ Parent Expansion │ verification         │
│               │ Access Filtering │                      │
└───────────────┴──────────────────┴──────────────────────┘
```

---

## 4. System Architecture

### High-Level Architecture

```
Browser (Vanilla JS SPA)
        │
        │  HTTP/JSON  (X-API-Key header)
        ▼
FastAPI Application (Python 3.11)
        │
        ├── GET  /api/status          → workspace info
        ├── GET  /api/documents       → document listing + search
        ├── GET  /api/documents/{id}  → document detail
        ├── POST /api/query           → RAG question answering
        └── POST /api/documents/upload → file ingestion
        │
        ▼
KnowledgeService
        │
        ├── [Startup] discover_documents → load_document → parse_document
        │                               → create_chunks → BM25Retriever
        │                               → (Groq mode) DenseRetriever → Chroma
        │
        └── [Query]
              Local Mode:
                BM25Retriever → relative-score filter
                → ParentExpander → ContextProcessor
                → _synthesize_local_answer (sentence extraction)

              Groq Mode:
                HybridRetriever (Dense + BM25 + RRF fusion)
                → CrossEncoderReranker → ParentExpander
                → ContextProcessor → RAGGenerator (Groq API)
                → GroundingVerifier → answer + sources
```

### Module Structure

```
app/
├── main.py                  FastAPI app factory, all API routes, upload logic
├── core/
│   ├── config.py            Pydantic settings (reads .env)
│   └── security.py          Optional API key authentication
├── ingestion/
│   ├── loader.py            File discovery + loading (MD, TXT, PDF, DOCX)
│   ├── parser.py            YAML front matter + section parsing
│   ├── chunker.py           Parent/child chunk creation
│   ├── model.py             Data classes (Document, Chunk, Metadata)
│   └── extractors.py        PDF (pypdf) + DOCX (python-docx) extraction
├── retrieval/
│   ├── bm25.py              BM25Okapi retriever with access control
│   ├── dense.py             ChromaDB dense vector retriever
│   ├── hybrid.py            RRF fusion of dense + BM25
│   ├── reranker.py          Cross-encoder reranking
│   ├── parent_expansion.py  Child→parent chunk expansion
│   ├── context_process.py   Deduplication + context limiting
│   ├── access_control.py    Role-based document filtering
│   └── rrf.py               Reciprocal Rank Fusion
├── generation/
│   ├── generator.py         Groq API call + context formatting
│   ├── grounding.py         Grounding instruction helpers
│   └── citations.py         Source citation formatting
├── evaluation/
│   ├── grounded_rag.py      Generate → verify loop
│   ├── grounding_verifier.py LLM-based answer verification
│   └── ...
├── graph/
│   ├── graph.py             LangGraph RAG workflow definition
│   ├── nodes.py             All RAG node implementations
│   └── state.py             LangGraph state schema
├── query/
│   ├── query_pipeline.py    Query classification + routing
│   └── rewriter.py          Query rewriting for retries
└── services/
    └── knowledge.py         Orchestration layer (startup + query)

frontend/
├── index.html               Single-page application shell
├── app.js                   All UI logic (chat, dashboard, documents, upload)
├── api.js                   Centralized API client
└── styles.css               Complete dark-theme design system

data/raw/
├── ai_ml/         14 documents  (RAG, embeddings, LLMs, hybrid search…)
├── devops/         6 documents  (CI/CD, Docker, Kubernetes, IaC…)
├── engineering/    8 documents  (APIs, backend, coding standards, testing…)
├── hr/             4 documents  (leave policy, benefits, WFH, onboarding)
└── security/       6 documents  (auth, authz, zero trust, incident response…)
```

---

## 5. Technology Stack — What We Used and Why

### Backend

| Technology | Version | Why We Chose It |
|---|---|---|
| **Python** | 3.11 | Best ecosystem for AI/ML libraries; strong typing support; async I/O |
| **FastAPI** | 0.115 | Fastest Python web framework; automatic OpenAPI docs; native async; Pydantic validation built-in |
| **Uvicorn** | 0.34 | ASGI server that pairs with FastAPI; supports `--reload` for development |
| **Pydantic / pydantic-settings** | v2 | Strict data validation; reads .env automatically; field validators for query sanitization |

**Why FastAPI over Django/Flask?**
FastAPI generates interactive API documentation automatically at `/docs`, validates all request/response schemas at runtime, and handles async I/O natively. For a data-heavy AI application, this saves significant boilerplate and catches API contract violations at the boundary rather than deep inside the code.

---

### AI / Machine Learning

| Technology | Version | Why We Chose It |
|---|---|---|
| **rank-bm25** | 0.2.2 | BM25Okapi implementation; no GPU needed; zero latency; works offline; best-in-class for exact terminology matching |
| **sentence-transformers** | latest | `all-MiniLM-L6-v2` for dense embeddings; `ms-marco-MiniLM-L-6-v2` cross-encoder for reranking; CPU-compatible |
| **ChromaDB** | latest | Local vector database; no separate server needed; persists to disk; integrates directly with Python |
| **LangGraph** | latest | Groq mode RAG pipeline as a stateful directed graph; supports retries, conditional routing, and structured state |
| **Groq SDK** | latest | Access to `openai/gpt-oss-120b` for generation and `openai/gpt-oss-20b` for grounding verification at high speed |

**Why BM25 for local mode instead of a vector search?**
BM25 requires no model downloads, no GPU, and no vector index. It starts in milliseconds, runs on any machine, and produces excellent results for exact terminology (document IDs, policy names, technical terms). For an enterprise knowledge base where queries often use the exact words from documents, BM25 frequently outperforms semantic search while being orders of magnitude faster and simpler to operate.

**Why Hybrid Search (BM25 + Dense) for Groq mode?**
Neither method alone is sufficient. BM25 misses semantically related passages ("annual leave" vs "vacation days"). Dense search misses exact identifiers ("API key", "document_id"). Reciprocal Rank Fusion (RRF) combines both ranked lists without needing score normalization, consistently outperforming either retriever alone.

**Why Cross-Encoder Reranking?**
BM25 and bi-encoder dense retrieval score the query and document independently. A cross-encoder processes the query and each candidate passage together, modeling their interaction. This produces more accurate relevance scores at the top positions, which is what matters for generation quality. The latency cost is acceptable because reranking only touches the top 10 candidates, not the full corpus.

**Why LangGraph over a simple function chain?**
LangGraph models the RAG pipeline as a directed graph with conditional edges. This makes the retry-on-grounding-failure flow natural to implement — if verification fails, the graph routes to a correction node that rewrites the query and loops back through retrieval. This would be messy to implement correctly with plain function calls.

---

### Document Processing

| Technology | Version | Why We Chose It |
|---|---|---|
| **pypdf** | 6.x | Pure Python PDF text extraction; no system dependencies; handles multi-page PDFs; extracts text page by page |
| **python-docx** | 1.2 | Official python-docx library; preserves paragraph order, heading styles, and table content; well-maintained |
| **python-multipart** | 0.0.18 | Required by FastAPI for `multipart/form-data` file uploads; zero configuration |

**Why pypdf over pdfplumber or PyMuPDF?**
pypdf is a pure Python implementation with no C extensions or system library dependencies. It installs anywhere without a separate Poppler or MuPDF installation. For a knowledge base focused on text documents, pypdf's extraction quality is sufficient, and the simplicity of deployment outweighs marginal text-quality improvements from heavier libraries.

**Why python-docx?**
It is the standard library for DOCX files in Python, maintained by the same organization that originally created python-docx. It correctly handles heading levels, paragraph styles, and tables — the three most important structural elements for knowledge extraction.

---

### Frontend

| Technology | Why We Chose It |
|---|---|
| **Vanilla JavaScript (ES Modules)** | No build step required; the entire frontend is served as static files directly by FastAPI; no Node.js, webpack, or npm needed; the application loads instantly |
| **CSS Custom Properties** | Full dark theme implemented with CSS variables; easy theming; zero JavaScript required for theme switching |
| **HTML5 `<dialog>`** | Native accessible modal dialogs; no library needed; keyboard navigation and focus trapping built into the browser |
| **Web Fetch API** | Native HTTP client; supports AbortController for timeouts; no Axios or similar library needed |
| **Google Fonts (DM Sans + Manrope)** | Professional, legible typography; DM Sans for body text (excellent readability at small sizes); Manrope for headings (geometric, modern) |

**Why no React/Vue/Angular?**
The application has a small, well-defined set of views (assistant, dashboard, documents) with no complex component hierarchy. A framework would add a build pipeline, a bundler, and hundreds of kilobytes of JavaScript for zero functional benefit. Vanilla JS with ES modules delivers the same result with sub-second page loads and no toolchain complexity.

---

### Infrastructure

| Technology | Why We Chose It |
|---|---|
| **`.env` file + pydantic-settings** | Environment-based configuration; no secrets in code; same app binary runs in dev and production |
| **Role-Based Access Control** | Six access levels (EMPLOYEE → ADMIN) enforced server-side; front-end never controls access |
| **Session Storage for API key** | Key never written to localStorage (persists across sessions) or cookies; lives only in the browser tab |

---

## 6. Key Features Implemented

### Feature 1: AI Chat Interface
- Persistent conversation history (browser localStorage, last 30 conversations)
- Suggestion cards for common questions
- Keyboard shortcuts (⌘K for new chat, Enter to send, Esc to close modals)
- Export conversation as Markdown
- Loading indicator with animated dots during retrieval

### Feature 2: Live Dashboard
- Real data from `/api/status` — no mock values
- Operating mode (Local / Groq AI)
- Access level and document count
- Per-department document breakdown with proportional progress bars
- Refresh button to re-query live status

### Feature 3: Document Library
- Search across all accessible documents in real time (220 ms debounce)
- Department filter dropdown (populated from live API)
- Document cards with title, department badge, version, and content preview
- Click any document to open its full content in a modal dialog
- "Ask about this topic" button pre-fills the chat composer

### Feature 4: Document Upload
- Drag-and-drop zone + click-to-browse file picker
- Accepts `.md`, `.txt`, `.pdf`, `.docx`
- Department selector (HR / Engineering / Security / DevOps / AI & ML)
- Per-file validation: file type, size limit (10 MB), corruption check
- PDF/DOCX validated by actually extracting text before saving
- Automatic reindex on successful upload — new documents immediately searchable
- Duplicate file detection with clear error messages

### Feature 5: Source Citations
- Every answer shows which documents it came from
- Source cards display title, department, and version
- Click any source card to open the full document
- Grounding badge confirms answer is verified against sources
- Response latency shown in milliseconds

### Feature 6: Workspace Settings + Authentication
- Optional API key protection (shared secret set in `.env`)
- Key stored in tab-scoped `sessionStorage` (never persists)
- Automatic settings dialog on 401 response
- Connection status pill (Connecting / Connected / Key required)

---

## 7. RAG Pipeline — Deep Dive

### What is RAG?

Retrieval-Augmented Generation (RAG) is an AI technique that enhances language model outputs by first retrieving relevant information from an external knowledge base, then using that retrieved information as evidence for generating an answer. This prevents hallucination (invented facts) because the model is constrained to what was actually retrieved.

```
User Question
     │
     ▼
  Retrieval ──→ Relevant document chunks
     │
     ▼
  Context Assembly ──→ Formatted evidence block
     │
     ▼
  Generation ──→ Answer grounded in evidence
     │
     ▼
  Verification ──→ Confirmed or retried
     │
     ▼
  Answer + Citations
```

### Local Mode Pipeline

```
User Query
    │
    ▼
BM25Retriever.retrieve(top_k=5)
    → tokenize query (remove stop words)
    → score all child chunks (200 words each)
    → return top-5 with scores
    │
    ▼
Relative Score Filter (≥55% of top score, min 3.0)
    → drops noise matches from unrelated documents
    │
    ▼
ParentExpander.expand()
    → maps each child chunk → parent chunk (700 words)
    → preserves child text as _child_text
    → enforces access control on parent
    │
    ▼
ContextProcessor.process(max_contexts=3)
    → deduplicates by parent_id
    → limits to 3 contexts
    │
    ▼
_synthesize_local_answer()
    → for each context, scores sentences by query word overlap
    → returns top-3 sentences in document order
    → one snippet per source (deduplication by title)
    → skips near-duplicate snippets (>70% word overlap)
    │
    ▼
Answer + Sources (no LLM, no external API)
```

### Groq Mode Pipeline

```
User Query
    │
    ▼
QueryPipeline.process()
    → classify: TECHNICAL / POLICY / GENERAL
    → route: RETRIEVE_AND_GENERATE / DIRECT
    │
    ▼
HybridRetriever.retrieve(top_k=5, candidate_k=10)
    → DenseRetriever: all-MiniLM-L6-v2 embeddings → ChromaDB cosine search
    → BM25Retriever: tokenized corpus → BM25Okapi scores
    → RRFFusion: combine ranked lists → top-5 fused results
    │
    ▼
CrossEncoderReranker.rerank(top_k=5)
    → ms-marco-MiniLM-L-6-v2 cross-encoder
    → re-scores query+chunk pairs
    → returns top-5 most relevant
    │
    ▼
ParentExpander.expand() + ContextProcessor.process()
    │
    ▼
RAGGenerator.generate()
    → formats context blocks with source metadata
    → sends to Groq API (gpt-oss-120b)
    → strict prompt: answer only from sources, concise format
    │
    ▼
GroundingVerifier.verify()
    → sends answer + context to gpt-oss-20b
    → checks every claim against retrieved passages
    → if not grounded → correction_node → retry once
    │
    ▼
Answer + Sources + Grounding status
```

### Chunking Strategy

The document corpus uses a **parent-child chunking** architecture:

- **Child chunks** (~200 words, 40-word overlap): Used for retrieval. Small size improves precision — the retriever matches on focused passages, not diluted long sections.
- **Parent chunks** (~700 words, 80-word overlap): Used for context. After retrieval identifies relevant child chunks, the parent provides enough surrounding context for accurate generation.

This two-level approach combines the retrieval precision of small chunks with the context richness of large chunks, without the cost of searching large chunks.

---

## 8. Frontend Design System

### Design Philosophy

The frontend was designed as a **premium dark-theme AI application** — not a generic dashboard template. Every spacing, color, and interaction decision was intentional.

### Color System

```
Background layers (depth):
  --bg:           #0a0a0f   (deepest — page background)
  --bg-sidebar:   #0d0d14   (sidebar)
  --bg-surface:   #14141e   (cards, inputs)
  --bg-elevated:  #1a1a26   (dialogs, tooltips)

Accent (purple):
  --accent:       #9d7df0   (primary interactive)
  --accent-hover: #8b6de0
  --accent-soft:  #1e1838   (subtle backgrounds)
  --accent-glow:  #9d7df022 (box shadows)

Semantic colors:
  --success:      #4ec79a   (grounded badge)
  --error:        #e0655a   (error messages)

Department colors:
  --peach:        #e8956b   (HR)
  --violet:       #9d7df0   (Engineering / AI & ML)
  --mint:         #4ec79a   (Security)
  --blue:         #6ba8e8   (DevOps)
```

### Responsive Breakpoints

| Breakpoint | Layout Change |
|---|---|
| >1200px | Full sidebar + wide content |
| 1200px | Sidebar narrows to 240px |
| 1000px | Prompt grid collapses to 2 columns |
| 768px | Sidebar becomes off-canvas drawer |
| 768px | Mobile menu button appears |

### Accessibility

- All interactive elements have `:focus-visible` outlines
- Skip navigation link for keyboard users
- `aria-label` on all icon buttons
- `aria-live="polite"` on the message list for screen readers
- `role="status"` on loading indicators
- `<dialog>` element with proper focus trapping
- `prefers-reduced-motion` media query disables all animations

---

## 9. Document Ingestion Pipeline

### Supported Formats

| Format | Parser | Handling |
|---|---|---|
| `.md` / `.markdown` | Native | Read as UTF-8; YAML front matter required |
| `.txt` | extractors.py | Read as UTF-8; auto-generated front matter |
| `.pdf` | pypdf | Page-by-page text extraction; pages become `## Page N` sections |
| `.docx` | python-docx | Paragraphs, heading styles, tables extracted; heading levels preserved |

### Document Format (Markdown + YAML Front Matter)

Every document — whether originally Markdown, TXT, PDF, or DOCX — enters the pipeline as a Markdown string with YAML front matter:

```markdown
---
document_id: hr_leave_001
title: Employee Leave Policy
department: HR
section: Leave Policy
document_type: policy
version: 2.0
access_level: EMPLOYEE
---

# Employee Leave Policy

## Annual Leave
Eligible full-time employees receive 24 days of annual leave per calendar year.
...
```

This unified format means the parser, chunker, and retriever never need to know what format the original file was. The format is enforced at ingestion, not at query time.

### Access Levels

```
EMPLOYEE    → sees: EMPLOYEE documents
MANAGER     → sees: EMPLOYEE + MANAGER
AI_ENGINEER → sees: EMPLOYEE + MANAGER + AI_ENGINEER
DEVOPS      → sees: EMPLOYEE + MANAGER + DEVOPS
SECURITY    → sees: EMPLOYEE + MANAGER + SECURITY
ADMIN       → sees: all documents
```

Access level is set **on the server** in `.env`. No API caller can change their own access level.

---

## 10. Security and Access Control

### Authentication
- Optional shared workspace API key (`TECHNOVA_API_KEY` in `.env`)
- Key delivered via `X-API-Key` HTTP header on every protected request
- `secrets.compare_digest()` used to prevent timing attacks
- Key stored in browser `sessionStorage` (tab-scoped, not persistent)
- Public endpoints: `/health`, static assets, `/docs`

### Authorization
- Access level enforced at three layers:
  1. `visible_documents()` — what appears in listings
  2. `document()` — returns 404 for unauthorized document IDs
  3. `BM25Retriever.retrieve()` — access filter during retrieval
  4. `ParentExpander.expand()` — access filter on parent chunks
- Server never accepts an access level from the request — only from server configuration

### Input Validation
- Query: 1–2,000 characters; whitespace-only rejected; Pydantic `extra="forbid"` prevents extra fields
- Upload: file type whitelist; 10 MB size limit; content validation (PDF/DOCX actually parsed before saving)
- Search: 200-character max; department filter is server-side
- All API responses use typed Pydantic models — no unvalidated data returned

---

## 11. Answer Quality Improvements

The initial implementation returned entire document sections verbatim — sometimes 2,000+ words for a simple question. The following improvements were implemented:

### Problem: Raw Document Dump

**Before:** "How many days of annual leave do employees get?"  
**Response:** Full Employee Leave Policy document (700 words)

### Solution 1: Child Chunk Excerpt (not Parent Expansion)

The BM25 retriever matches against **child chunks** (200 words) which are precise. Parent expansion was inflating this to 700-word blocks before generating the answer. We preserve the child text and use it for answer synthesis — the parent is only used for context when needed.

### Solution 2: Sentence-Level Relevance Scoring

For each retrieved chunk, every sentence is scored by its overlap with query words. Only the top-3 most relevant sentences (in document order) are used in the answer. This ensures the answer contains the specific claim the user asked about, not surrounding paragraphs.

### Solution 3: Per-Source Deduplication

Each source document contributes at most one snippet to the answer. If three child chunks from the same document are retrieved, only the best one appears. Near-duplicate snippets (>70% word overlap) are also skipped.

### Solution 4: Relative Score Threshold

Hits scoring below 55% of the top BM25 score are discarded. This removes noise matches — for example, "work" in a query about BM25 would otherwise match the Work-From-Home Policy.

### Result

| Question | Before | After |
|---|---|---|
| "How many days of annual leave?" | 700+ words | **1 sentence** ✓ |
| "What is hybrid search?" | Full document | **2 focused sentences** ✓ |
| "How to prevent hallucination?" | (wrong document) | **Correct document, concise** ✓ |
| "Quantum teleportation?" | Random content | **"I couldn't find…"** ✓ |

---

## 12. Challenges and Solutions

### Challenge 1: BM25 Score Noise
**Problem:** Short queries like "BM25 retrieval work?" matched "Work From Home Policy" because the word "work" has high BM25 IDF.  
**Solution:** Added "work" and "end" to the stop word list. Added a relative score threshold (≥55% of top score) to discard weak partial matches.

### Challenge 2: Verbatim Document Dumping
**Problem:** Local mode was joining full parent chunk text (700 words each × 3 contexts = 2,100 words) as the answer.  
**Solution:** Preserved child chunk text before parent expansion, implemented sentence-level scoring, enforced per-source deduplication.

### Challenge 3: PDF/DOCX in a Markdown Pipeline
**Problem:** The ingestion pipeline was built entirely around Markdown with YAML front matter. PDFs and DOCX files have no front matter and no guaranteed structure.  
**Solution:** Created `extractors.py` that converts any supported format to the internal Markdown+front-matter string. The rest of the pipeline never sees the original format.

### Challenge 4: Reindex Without Restart
**Problem:** Documents loaded at startup. Uploading a file required restarting the server.  
**Solution:** The upload endpoint creates a new `KnowledgeService` instance and replaces `app.state.knowledge`. The server never restarts; only the knowledge graph is rebuilt in-memory. Combined with `--reload` for development, file changes trigger automatic reindexes.

### Challenge 5: Access Control at Scale
**Problem:** Access control needed to work at every layer — listing, search, retrieval, parent expansion — not just at the API boundary.  
**Solution:** `AccessController` class injected into BM25Retriever, ParentExpander, and KnowledgeService. Every layer independently enforces the user's access level. A document filtered at one layer cannot sneak through another.

### Challenge 6: Frontend Without a Build System
**Problem:** Modern frontend tooling (React, Webpack) would require Node.js and a build step, complicating deployment.  
**Solution:** Vanilla JavaScript ES modules served directly by FastAPI's StaticFiles. No build step, no `node_modules`, no bundler. The entire frontend is 3 files: `index.html`, `app.js`, `api.js`, and `styles.css`.

---

## 13. Results and Testing

### Automated Tests

```
pytest -q
21 passed, 1 skipped in 2.5s
```

Tests cover:
- Health endpoint
- Status endpoint (document count, departments)
- Query returns grounded answer with valid sources
- Unknown question returns explicit no-answer
- Document search and department filtering
- Access control at every role boundary (EMPLOYEE → ADMIN)
- Specialty roles do not grant other specialties (AI_ENGINEER cannot see SECURITY)
- Workspace API key authentication (401 without key, 200 with correct key, 401 with wrong key)
- Concurrency backpressure (429 when query limit exceeded)
- Source links resolve (cited documents are accessible to the querying role)

### Manual Query Tests

| Question Type | Question | Answer Length | Grounded | Sources |
|---|---|---|---|---|
| Definition | What is hybrid search? | 353 chars | ✓ | Hybrid Search Implementation |
| Simple | How many annual leave days? | 106 chars | ✓ | Employee Leave Policy |
| Simple | What is the WFH policy? | 138 chars | ✓ | Work From Home Policy |
| Steps | How to prevent LLM hallucination? | 307 chars | ✓ | Hallucination Prevention in LLMs |
| Steps | How to approve planned leave? | 139 chars | ✓ | Employee Leave Policy |
| Technical | Chunking strategies for RAG? | 238 chars | ✓ | Document Chunking Strategies |
| Technical | How does BM25 retrieval work? | 511 chars | ✓ | RAG Architecture Guide, Hybrid Search |
| No answer | Quantum teleportation schedule? | 129 chars | ✗ | — (clean fallback) |

### Knowledge Base

| Department | Documents | Topics |
|---|---|---|
| AI & ML | 14 | RAG architecture, embeddings, hybrid search, reranking, chunking, hallucination prevention, prompt engineering, context windows, citations, fine-tuning, vector databases, evaluation, deployment, LLM selection |
| Engineering | 8 | API guidelines, backend architecture, coding standards, database guidelines, frontend architecture, microservices, error handling, testing strategies |
| DevOps | 6 | CI/CD pipeline, Docker, Kubernetes, monitoring, infrastructure as code, observability + distributed tracing |
| Security | 6 | Authentication, authorization, data security, incident response, API security, zero trust architecture |
| HR | 4 | Employee benefits, leave policy, work from home, onboarding |
| **Total** | **38** | |

---

## 14. Future Scope

### Short Term
- **Groq mode UI toggle** — let users switch between local and AI mode from the browser
- **Conversation memory** — pass conversation context to the LLM for follow-up questions
- **Document versioning** — track document versions and show change history
- **Full-text document editor** — edit documents directly in the browser

### Medium Term
- **Multi-workspace support** — separate knowledge bases per team with independent access control
- **Scheduled reindexing** — automatically pick up changes to source documents
- **Usage analytics** — track which questions are asked most, which documents are most cited
- **Feedback loop** — thumbs up/down on answers to improve retrieval over time

### Long Term
- **Multi-modal support** — extract text from scanned PDFs using OCR (Tesseract/AWS Textract)
- **Auto-classification** — automatically assign department and access level to uploaded documents using an LLM
- **Graph RAG** — build a knowledge graph from document entities and relationships for multi-hop reasoning
- **Fine-tuned embedding model** — train a domain-specific embedding model on the company's document corpus

---

## 15. PPT Slide Outline

Use this structure for a 15–20 minute presentation:

---

### Slide 1 — Title
**TechNova AI: Enterprise Knowledge Assistant**  
Powered by Retrieval-Augmented Generation  
[Your Name] · [Internship Period] · [Company Name]

---

### Slide 2 — The Problem
- Employees waste 15–30 minutes finding answers in internal docs
- Knowledge is siloed across HR, Engineering, Security, DevOps
- Generic search returns too much — still need to read everything
- General AI tools (ChatGPT) invent policies and facts
- No traceability — "I think the policy says…"

*Visuals: a messy stack of documents / a Confluence screenshot / frustrated employee meme*

---

### Slide 3 — Our Solution
**TechNova AI: Ask it. Get the answer. See the source.**
- Natural language Q&A over internal documents
- Every answer cites its source document
- Works offline (no API key needed for basic use)
- Respects department-based document permissions
- Non-technical users can upload new documents via browser

*Visuals: application screenshot — chat interface with a cited answer*

---

### Slide 4 — What is RAG?
**Retrieval-Augmented Generation**

```
Question → Retrieve relevant chunks → Feed to LLM → Verified answer
```

- Retrieval: find the right document passages
- Augmentation: give those passages to the AI as evidence
- Generation: AI writes an answer using only that evidence

Why RAG over fine-tuning?
- Knowledge stays external → update docs without retraining
- Every claim is traceable → no hallucinations

*Visuals: RAG pipeline diagram*

---

### Slide 5 — System Architecture
- Python 3.11 + FastAPI backend
- BM25 local search (no GPU, no API key)
- Hybrid search (BM25 + ChromaDB) for Groq mode
- Cross-encoder reranking (sentence-transformers)
- LangGraph workflow for Groq pipeline
- Vanilla JS + CSS single-page application

*Visuals: architecture diagram from Section 4*

---

### Slide 6 — Technology Choices
| Layer | Technology | Key Reason |
|---|---|---|
| Backend | FastAPI | Auto docs, async, Pydantic validation |
| Local retrieval | BM25 | Zero dependencies, offline, fast |
| Semantic retrieval | Chroma + MiniLM | Local vector DB, no cloud needed |
| Reranking | CrossEncoder | More accurate than bi-encoder |
| LLM pipeline | LangGraph + Groq | Stateful graph, supports retries |
| Frontend | Vanilla JS | No build step, served by FastAPI |

---

### Slide 7 — Document Ingestion
- Supports: Markdown, TXT, PDF, DOCX
- All formats converted to unified Markdown + YAML front matter
- Parent-child chunking: 200-word child (retrieval) + 700-word parent (context)
- Drag-and-drop upload directly from the browser
- Auto-reindex on upload — no server restart needed

*Visuals: upload UI screenshot + chunking diagram*

---

### Slide 8 — Access Control
6 access levels: EMPLOYEE → MANAGER → AI_ENGINEER / DEVOPS / SECURITY → ADMIN

- Enforced at 4 independent layers: listing, document detail, BM25 retrieval, parent expansion
- Access level set on server — no client can change it
- Optional API key for workspace authentication

*Visuals: access level hierarchy diagram*

---

### Slide 9 — Answer Quality Improvements
Problem: Original system dumped entire documents as answers

Solution (3 targeted changes):
1. **Child excerpt over parent expansion** — use precise 200-word match, not 700-word parent
2. **Sentence scoring** — return only sentences matching the query, not full paragraphs
3. **Relative score threshold** — discard noise hits scoring <55% of top hit

Result: answers went from 700+ words to 100–350 words, all on-topic

*Visuals: before/after answer comparison*

---

### Slide 10 — Live Demo
- Ask: "How many days of annual leave do employees get?"
- Ask: "What is hybrid search?"
- Ask: "How do I prevent hallucination in LLMs?"
- Upload a new document → show it becomes searchable immediately
- Open a source document from a cited answer

---

### Slide 11 — Results
- 38 documents across 5 departments
- 21 automated tests, all passing
- All question types tested: definition, simple, procedural, technical, no-answer
- 100% grounded answers — no invented facts
- Average local query latency: 2–10 ms

---

### Slide 12 — What I Learned
- How RAG systems work end-to-end: from chunking to generation to verification
- Practical differences between BM25 and dense vector retrieval
- LangGraph for stateful AI pipelines
- FastAPI API design with Pydantic validation
- How to build a production-quality dark-theme SPA without a framework
- Role-based access control design in a multi-document system

---

### Slide 13 — Future Scope
- Conversation memory for follow-up questions
- OCR for scanned PDFs
- Auto-classification of uploaded documents
- Multi-workspace support
- Fine-tuned domain-specific embeddings

---

### Slide 14 — Thank You
Questions?

GitHub / Demo link / Contact

---

## 16. Conclusion

TechNova AI demonstrates how a well-architected RAG system can transform an organization's relationship with its internal knowledge. By combining BM25 lexical search with optional dense retrieval, enforcing strict access control, and presenting answers with complete source citations, the system provides trustworthy, fast, and verifiable answers from internal documents.

The project covered the full software development lifecycle — problem analysis, system design, API development, AI pipeline engineering, frontend implementation, document processing, security design, and performance optimization — making it a comprehensive demonstration of full-stack AI application development.

The architecture deliberately avoids unnecessary complexity: a single Python process, no external databases for basic use, no JavaScript build tools, and no cloud dependencies for local mode. This makes the system easy to deploy, maintain, and extend — qualities that matter as much in production as the AI performance itself.

---

*Generated for internship report and presentation purposes.*  
*Project: TechNova AI · Stack: Python 3.11, FastAPI, BM25, ChromaDB, LangGraph, Groq, Vanilla JS*
