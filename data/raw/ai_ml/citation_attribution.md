---
document_id: ai_citations_001
title: Citation and Source Attribution in RAG
department: AI & ML
section: Citations
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Citation and Source Attribution in RAG

## Why Citations Matter
Citations link each claim in an answer to the specific source passage it was derived from. This allows users to verify answers, builds trust in the system, and provides a traceable audit trail. Without citations, users cannot distinguish grounded answers from plausible-sounding fabrications.

## Source Metadata
Each retrieved passage should carry complete metadata: document ID, title, department, section, and version. This metadata travels with the passage through retrieval, reranking, and generation. The generation layer uses it to construct citation references that point to the correct source document.

## Inline References
Inline references mark which part of the answer is supported by which source. The model can be instructed to place a source number after each claim, such as "annual leave is 24 days [1]." The frontend then renders these references as clickable links to the source document.

## Excerpt Extraction
For each cited source, extract the specific passage that supports the claim. The excerpt should be the exact text from the document, not a paraphrase. Excerpts allow users to verify the claim without opening the full document. Limit excerpt length to avoid overwhelming the answer with source text.

## Citation Completeness
Every factual claim in the answer should have a corresponding citation. If a claim cannot be traced to a source passage, it may be a hallucination. Verification systems can check citation completeness by matching answer claims against cited source excerpts.

## Deduplication of Sources
When multiple retrieved passages come from the same document, cite the document once rather than repeating it for each passage. Deduplicate sources by document ID. Present unique sources in a numbered list so the user can see the full set of documents that informed the answer.

## Frontend Rendering
The frontend should render citations as interactive elements. Each citation links to the source document detail view. The source list should show the document title, department, and version. Clicking a citation opens the document with the relevant passage highlighted or scrolled into view.

## Access Control
Citations must respect access control. A source that the user cannot access should not appear in the citation list. The retrieval layer filters by access level, and the generation layer should receive only accessible sources. The frontend should never display a citation to a document the user is not authorized to see.
