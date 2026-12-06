---
document_id: ai_context_window_001
title: Context Window Management
department: AI & ML
section: Context Management
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Context Window Management

## The Context Window
The context window is the maximum number of tokens a language model can process in a single request. It must accommodate the system prompt, retrieved context, the user question, and the model response. Managing this budget is essential for response quality and cost control.

## Budget Allocation
Divide the context window into segments: system prompt, retrieved context, user query, and response space. Reserve the largest portion for retrieved context, as this is the core of retrieval-augmented generation. Keep the system prompt concise. Ensure the response space is large enough for complete answers.

## Context Truncation
When retrieved passages exceed the available context budget, truncate or select a subset. Prioritize passages with higher relevance scores. Remove passages that are redundant or overlapping. Truncation should preferentially remove less relevant content rather than cutting passages mid-sentence.

## Deduplication
Retrieved passages often overlap, especially when parent expansion is used. Deduplicate by removing passages with high content similarity before sending them to the model. Deduplication reduces token usage and prevents the model from over-weighting repeated information.

## Passage Ordering
Order context passages by relevance, with the most relevant first. Language models attend more closely to the beginning and end of the context window. Placing the most relevant passages first improves answer quality. If source numbering is used, maintain consistent ordering between the context and citation references.

## Token Counting
Track token counts for system prompts and context blocks. Use the model tokenizer for accurate counts. Approximate counting by word or character count is acceptable for monitoring but should not be relied upon for hard limits. Log token usage to identify prompts that are consuming excessive budget.

## Dynamic Adjustment
Adjust the number of retrieved passages based on available context budget. When the system prompt is long or the query is complex, reduce the number of passages. When the system prompt is short, increase the passage count. Dynamic adjustment maximizes the use of available context without exceeding limits.

## Cost Implications
Token usage directly affects API cost. Longer context means higher per-request cost. Optimizing context length reduces both cost and latency. Regularly review the average context length and trim unnecessary content. The goal is to provide sufficient evidence for accurate answers without wasting tokens on irrelevant content.
