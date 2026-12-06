---
document_id: ai_chunking_001
title: Document Chunking Strategies
department: AI & ML
section: Chunking
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Document Chunking Strategies

## Overview
Chunking breaks long documents into smaller units for retrieval and generation. The chunking strategy directly affects retrieval quality, context relevance, and answer accuracy. Poorly chunked documents can split important context across boundaries, making retrieval less effective.

## Chunk Size
Choose a chunk size that balances context completeness with retrieval precision. Chunks that are too large dilute relevance scores and consume context budget. Chunks that are too small lose surrounding context. A child chunk size of approximately 200 words with parent chunks of 700 words is a reasonable starting point for most knowledge-base documents.

## Overlap
Overlap between chunks preserves context that would otherwise be lost at boundaries. A 10 to 20 percent overlap is typical. Overlap ensures that a relevant passage split across two chunks is still retrievable from at least one of them. Too much overlap wastes storage and computation without improving results.

## Hierarchical Chunking
A parent-child approach stores both a larger parent chunk and smaller child chunks. Retrieval matches against the compact child chunks for precision, then expands to the parent for context completeness. This preserves the benefits of both small and large chunks without storing redundant content.

## Section-Aware Chunking
Chunk along document section boundaries rather than at fixed character counts. A new section heading is a natural boundary that preserves semantic coherence within each chunk. Section-aware chunking produces chunks that are more self-contained and easier to cite.

## Metadata Propagation
Every chunk should carry the document metadata, including document ID, title, department, version, and access level. Metadata propagation ensures that retrieval results can be filtered by access permissions and traced back to the correct source document.

## Sliding Window
A sliding window approach moves through the text at a fixed step size, creating overlapping windows. This is simple to implement and works well for unstructured text. The step size should be smaller than the chunk size to create the overlap.

## Evaluation
Evaluate chunking strategies using retrieval metrics such as recall and precision on a labeled dataset. Compare strategies by holding the retrieval model constant and varying only the chunking parameters. The best strategy is the one that maximizes relevant retrieval while minimizing irrelevant context.

## Common Pitfalls
Avoid splitting tables and code blocks across chunk boundaries. Avoid chunks that begin or end mid-sentence. Avoid uniform chunk sizes for documents with very different structures. Each document type may benefit from a slightly different approach.
