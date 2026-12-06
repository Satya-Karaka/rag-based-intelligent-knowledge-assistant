---
document_id: ai_hallucination_001
title: Hallucination Prevention in LLMs
department: AI & ML
section: Hallucination Prevention
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Hallucination Prevention in LLMs

## What Is Hallucination
Hallucination occurs when a language model generates text that appears plausible but is factually incorrect or unsupported by the provided evidence. In a retrieval-augmented system, hallucination means the answer contains claims not grounded in the retrieved documents. This is a critical quality and trust problem for knowledge-base applications.

## Grounding Verification
After generation, verify that every claim in the answer is supported by the retrieved context. A verification model checks whether the answer can be entailed from the source passages. If verification fails, the system can retry generation with adjusted instructions or return a no-answer response.

## Prompt-Level Mitigation
Instruct the model explicitly to answer only from the provided context. Include instructions such as "if the answer is not in the provided passages, say you do not have enough information." Reinforce this instruction in the system prompt and repeat it near the end of the context block where it has the most influence on generation.

## Temperature and Sampling
Use low temperature settings for factual generation. High temperature increases creativity but also increases the likelihood of unsupported claims. A temperature of zero or near-zero produces the most deterministic and grounded output for knowledge-base question answering.

## Source Attribution
Require the model to cite the source passage for each claim. When the model must justify each statement with a source reference, it is less likely to generate unsupported content. Citation requirements also make it easier for users to verify answers and for the system to detect hallucinated claims.

## Context Sufficiency
Before generation, check whether the retrieved context actually contains information relevant to the query. If no passages match the query topic, return a no-answer response rather than asking the model to generate from insufficient context. A relevance threshold on retrieval scores helps identify insufficient context.

## Retry Strategies
When grounding verification fails, retry generation once with a stricter prompt. If the retry also fails verification, return the verification failure message to the user rather than presenting an unverified answer. Never silently fall back to a lower-quality response without informing the user.

## Monitoring
Log cases where verification fails or where users report incorrect answers. Track the rate of verification failures over time. An increase in failures may indicate a knowledge gap, a prompt regression, or a model behavior change. Use this data to improve the knowledge base and prompt design.
