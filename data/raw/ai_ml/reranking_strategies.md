---
document_id: ai_reranking_001
title: Reranking and Relevance Scoring
department: AI & ML
section: Reranking
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Reranking and Relevance Scoring

## Purpose
Reranking refines the candidate set produced by initial retrieval. The first-stage retriever is optimized for speed and recall, while the reranker is optimized for precision. The reranker examines each candidate in the context of the query and assigns a more accurate relevance score.

## Cross-Encoder Reranking
A cross-encoder takes the query and each candidate passage as a single input and produces a relevance score. Unlike bi-encoder retrieval, which encodes the query and passages independently, the cross-encoder attends to the interaction between query and passage tokens. This produces more accurate relevance scores at the cost of higher latency.

## Two-Stage Pipeline
The standard pipeline retrieves a broad candidate set using fast first-stage retrieval, then reranks the top candidates with a cross-encoder. The first stage should over-retrieve to ensure relevant passages are not missed. The reranker then narrows the set to the most relevant passages for generation.

## Model Selection
Choose a reranker model trained on relevance data. A cross-encoder trained on search relevance data provides strong results for knowledge-base applications. Smaller models are faster but less accurate. Evaluate the tradeoff between latency and quality on a representative query set before committing to a model.

## Score Thresholds
Apply a minimum relevance score threshold to filter out low-quality matches. Thresholds prevent marginally relevant passages from entering the generation context. Tune the threshold using an evaluation dataset to find the point where recall and precision are balanced for the specific corpus.

## Batch Processing
Process reranking candidates in batches to balance throughput and memory usage. Batch size depends on the model and available hardware. Smaller batches reduce memory pressure but increase the number of forward passes. Profile different batch sizes to find the optimal setting.

## Caching
Cache reranking results for repeated queries. If the same query is asked multiple times within a session, returning cached reranked results avoids redundant model inference. Use a time-limited cache to avoid serving stale results when the knowledge base changes.

## Evaluation
Measure reranking effectiveness using metrics such as normalized discounted cumulative gain and mean reciprocal rank. Compare the reranked order to the first-stage order to quantify improvement. A good reranker should improve precision at the top positions without significantly reducing recall.
