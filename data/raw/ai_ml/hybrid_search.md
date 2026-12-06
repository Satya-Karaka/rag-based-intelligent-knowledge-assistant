---
document_id: ai_hybrid_search_001
title: Hybrid Search Implementation
department: AI & ML
section: Hybrid Search
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Hybrid Search Implementation

## What Is Hybrid Search
Hybrid search combines lexical retrieval, such as BM25, with dense semantic retrieval. Lexical retrieval excels at matching exact terminology, names, and identifiers. Dense retrieval captures semantic similarity even when the query and document use different wording. Combining both produces more robust results than either method alone.

## When to Use Hybrid Search
Use hybrid search when the knowledge base contains both technical documents with specific terminology and natural-language policies where paraphrasing is common. Pure lexical search misses semantically related passages that use different words. Pure dense search may miss exact keyword matches that are highly relevant.

## BM25 Component
BM25 scores documents based on term frequency, inverse document frequency, and document length normalization. It is fast, requires no model training, and works well for keyword-heavy queries. BM25 scores are not comparable across different queries, so they should be normalized or used only for ranking within a single query.

## Dense Retrieval Component
Dense retrieval encodes the query and document chunks into vector embeddings and ranks by cosine similarity. The embedding model determines the quality of semantic matching. A general-purpose sentence embedding model provides good baseline performance for most knowledge-base applications.

## Score Fusion
Score fusion combines the ranked results from BM25 and dense retrieval into a single ranking. Reciprocal rank fusion is a simple and effective method that does not require score calibration. It assigns a combined score based on the reciprocal of each result rank across both retrievers. Weighted fusion allows tuning the contribution of each retriever when one is known to perform better for a given corpus.

## Top-K Selection
Retrieve a larger candidate set from each retriever and fuse the top results, then apply a final top-K cutoff. A candidate pool of 20 to 50 from each retriever gives the fusion algorithm enough material to produce a good final ranking. The final K should match the number of context passages the generation model can effectively use.

## Access Control
Apply access-level filtering before retrieval scoring or as a post-retrieval filter. Filtering before scoring avoids wasted computation on inaccessible documents. Filtering after scoring is simpler to implement when access control is applied at the service layer. Both approaches must guarantee that inaccessible content is never returned to an unauthorized user.

## Performance Considerations
BM25 is CPU-bound and very fast. Dense retrieval requires an embedding model and a vector index, which adds startup time and memory usage. Cache embeddings for the document corpus so repeated queries do not re-encode the same chunks. The vector index should persist to disk to avoid rebuilding on every restart.
