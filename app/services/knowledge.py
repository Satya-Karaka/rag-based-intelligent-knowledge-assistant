"""Load the knowledge base once and expose the existing retrieval/generation stack."""

from dataclasses import asdict
import hashlib
import re
import threading
import time

from app.ingestion.chunker import create_chunks
from app.ingestion.loader import discover_documents, load_document
from app.ingestion.parser import parse_document
from app.retrieval.access_control import AccessController
from app.retrieval.bm25 import BM25Retriever
from app.retrieval.context_process import ContextProcessor
from app.retrieval.parent_expansion import ParentExpander


# ---------------------------------------------------------------------------
# Local-mode answer synthesis
# ---------------------------------------------------------------------------

def _extract_relevant_sentences(query: str, text: str, max_sentences: int = 4) -> str:
    """Return the sentences from *text* that are most relevant to *query*.

    Strategy: score each sentence by the fraction of non-stop query words it
    contains, then return up to *max_sentences* top-scoring sentences in their
    original document order.
    """
    STOP = set(
        "a an and are as at be by can do does for from how i in is it me of on "
        "or our please should tell that the their this to us what when where "
        "which who with you your".split()
    )

    query_words = {w for w in re.findall(r"[a-z0-9]+", query.lower()) if w not in STOP}
    if not query_words:
        # Fall back to first max_sentences sentences
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        return " ".join(sentences[:max_sentences])

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 20]
    if not sentences:
        return text[:600]

    scored = []
    for idx, sentence in enumerate(sentences):
        words = set(re.findall(r"[a-z0-9]+", sentence.lower()))
        overlap = len(query_words & words) / len(query_words)
        scored.append((overlap, idx, sentence))

    # Take top-scoring sentences, restore original order
    top = sorted(scored, key=lambda x: x[0], reverse=True)[:max_sentences]
    top_in_order = sorted(top, key=lambda x: x[1])
    selected = [s for score, _idx, s in top_in_order if score > 0]

    # If nothing overlapped, just take the first max_sentences sentences
    if not selected:
        selected = [s for _score, _idx, s in sorted(scored, key=lambda x: x[1])[:max_sentences]]

    return " ".join(selected)


def _synthesize_local_answer(query: str, contexts: list) -> str:
    """Build a concise, question-focused answer from local BM25 contexts.

    Each context contributes at most one relevant snippet, attributed to its
    source document.  Duplicate sources are collapsed; near-duplicate snippets
    are skipped.  The result is a readable response rather than a raw document dump.
    """
    if not contexts:
        return ""

    parts = []
    seen_titles: set[str] = set()
    seen_words: set[str] = set()

    for ctx in contexts:
        title = ctx.get("metadata", {}).get("title", "")
        raw = ctx.get("_excerpt") or ctx.get("content", "")[:400]

        snippet = _extract_relevant_sentences(query, raw, max_sentences=3)
        if not snippet:
            continue

        # Skip if this source has already contributed a snippet.
        if title and title in seen_titles:
            continue

        # Skip if >70 % of this snippet's words have already appeared.
        snippet_words = set(snippet.lower().split())
        overlap = len(snippet_words & seen_words) / max(len(snippet_words), 1)
        if overlap > 0.7:
            continue

        seen_titles.add(title)
        seen_words |= snippet_words

        if title:
            parts.append(f"**{title}:** {snippet}")
        else:
            parts.append(snippet)

    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# KnowledgeService
# ---------------------------------------------------------------------------

class KnowledgeService:
    def __init__(self, settings):
        self.settings = settings
        self.access = AccessController()
        self.documents = {}
        parents, children = [], []
        digest = hashlib.sha256()
        for path in discover_documents(settings.knowledge_dir):
            raw = load_document(path)
            digest.update(raw.encode())
            document = parse_document(raw)
            self.access.validate_access_level(document.metadata.access_level)
            document_id = document.metadata.document_id
            if document_id in self.documents:
                raise ValueError(f"Duplicate document ID: {document_id}")
            self.documents[document_id] = document
            new_parents, new_children = create_chunks(document)
            parents.extend(new_parents)
            children.extend(new_children)
        self.chunks = [
            {
                "id": c.child_id,
                "text": c.content,
                "metadata": {**asdict(c.metadata), "parent_id": c.parent_id},
            }
            for c in children
        ]
        self.bm25 = BM25Retriever(self.chunks) if self.chunks else None
        self.expander = ParentExpander(parents)
        self.processor = ContextProcessor(max_contexts=3)
        self.graph = None
        self.graph_lock = threading.Lock()
        if settings.rag_mode == "groq":
            if not settings.groq_api_key:
                raise ValueError(
                    "RAG_MODE=groq requires GROQ_API_KEY. Use RAG_MODE=local for local search."
                )
            if not children:
                raise ValueError("Groq mode requires at least one knowledge document.")
            from app.graph.graph import RAGGraph
            from app.retrieval.dense import DenseRetriever

            dense = DenseRetriever(
                persist_directory=str(settings.vectorstore_dir),
                collection_name=f"technova_{digest.hexdigest()[:16]}",
            )
            dense.add_chunks(children)
            self.graph = RAGGraph(dense, self.bm25, parents)

    def visible_documents(self):
        return [
            d
            for d in self.documents.values()
            if self.access.can_access(self.settings.access_level, d.metadata.access_level)
        ]

    def document(self, document_id):
        document = self.documents.get(document_id)
        if document and self.access.can_access(
            self.settings.access_level, document.metadata.access_level
        ):
            return {**asdict(document.metadata), "content": document.content}
        return None

    def list_documents(self, search="", department=None):
        words = search.casefold().split()
        return [
            {**asdict(d.metadata), "preview": re.sub(r"[#*`\n]+", " ", d.content).strip()[:180]}
            for d in self.visible_documents()
            if (not department or d.metadata.department == department)
            and all(w in (d.metadata.title + " " + d.content).casefold() for w in words)
        ]

    def query(self, query):
        started = time.perf_counter()
        if self.graph:
            # RAGGraph's tracer is mutable. Serialize invocations to isolate requests.
            with self.graph_lock:
                result = self.graph.run(query, user_access_level=self.settings.access_level)
            if result.get("error"):
                raise RuntimeError("The AI provider could not complete the request.")
            contexts = result.get("contexts", [])
        else:
            hits = (
                self.bm25.retrieve(query, top_k=5, user_access_level=self.settings.access_level)
                if self.bm25
                else []
            )
            # Keep only hits that are meaningfully relevant.
            # Use a relative threshold (≥55 % of the top score) to filter out
            # noise hits — e.g. "work" matching Work-from-Home when asking about BM25.
            hits = [hit for hit in hits if hit["score"] > 0]
            if hits:
                top_score = hits[0]["score"]
                hits = [h for h in hits if h["score"] >= max(top_score * 0.55, 3.0)]

            # Preserve the child-level text (precise ~200-word chunk) before
            # parent expansion replaces it with the 700-word parent block.
            for hit in hits:
                hit["_child_text"] = hit.get("text", "")

            expanded = self.expander.expand(hits, self.settings.access_level)
            contexts = self.processor.process(expanded)

            # Annotate each context with the child-hit excerpt so answer
            # synthesis uses the precise matched passage, not the full parent.
            for ctx in contexts:
                matched_child = next(
                    (h["_child_text"] for h in hits
                     if h.get("metadata", {}).get("parent_id") == ctx.get("parent_id")),
                    None,
                )
                ctx["_excerpt"] = matched_child or ctx.get("content", "")[:400]

            answer = _synthesize_local_answer(query, contexts)
            result = {
                "answer": answer
                or "I couldn\u2019t find a matching passage in the documents available to you."
                   " Try a more specific topic, or browse the knowledge library.",
                "grounded": bool(contexts),
                "verification_reason": "Relevant passages from the knowledge base; no AI generation."
                if contexts
                else "No matching passages found.",
                "route": "DIRECT",
                "retry_count": 0,
                "sources": [c["metadata"] for c in contexts],
            }

        sources, seen = [], set()
        for source in result.get("sources", []):
            document_id = source.get("document_id")
            document = self.document(document_id)
            if not document or document_id in seen:
                continue
            seen.add(document_id)
            excerpt = next(
                (
                    c.get("_excerpt") or c["content"][:300]
                    for c in contexts
                    if c.get("metadata", {}).get("document_id") == document_id
                ),
                "",
            )
            sources.append(
                {
                    key: document[key]
                    for key in ("document_id", "title", "department", "section", "version")
                }
            )
            sources[-1]["excerpt"] = excerpt[:700]
        return {
            "answer": result["answer"],
            "sources": sources,
            "grounded": bool(result.get("grounded")),
            "verification_reason": result.get("verification_reason", ""),
            "mode": self.settings.rag_mode,
            "route": result.get("route", "DIRECT"),
            "retry_count": result.get("retry_count", 0),
            "latency_ms": round((time.perf_counter() - started) * 1000, 1),
        }
