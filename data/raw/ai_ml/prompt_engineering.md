---
document_id: ai_prompt_eng_001
title: Prompt Engineering Guide
department: AI & ML
section: Prompt Engineering
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Prompt Engineering Guide

## Purpose
This guide defines the principles and practices for crafting effective prompts when building retrieval-augmented generation systems. Well-structured prompts reduce hallucination, improve answer relevance, and make output more predictable across different language models.

## System Prompts
A system prompt sets the operating constraints for the model. It should define the assistant role, the source of truth, and what to do when evidence is insufficient. Keep system prompts concise but complete. Avoid vague instructions like "be helpful" and instead specify concrete boundaries such as "answer only from the provided context" or "state when the answer is not in the sources."

## Context Formatting
Present retrieved evidence in a consistent structure. Number each source passage so the model can reference it by index. Separate context blocks with clear delimiters. The model should never guess which passage is authoritative; the prompt should make the structure unambiguous.

## Instruction Clarity
Use direct, specific instructions. Write "summarize the following passages in three sentences" rather than "give me a summary." Quantitative constraints produce more consistent output. State what the model should and should not do, rather than only what it should produce.

## Chain-of-Thought
For multi-step reasoning, ask the model to work through its reasoning before producing the final answer. This improves accuracy on questions that require combining information from multiple sources. Use phrases like "first identify the relevant passages, then compose the answer" to guide the process.

## Grounding Instructions
Explicitly instruct the model to base every factual claim on the retrieved context. Include a fallback instruction for when no relevant evidence is found. A grounded prompt should make it clear that inventing facts is never acceptable, even if the question seems answerable from general knowledge.

## Few-Shot Examples
Provide one or two example question-answer pairs to establish the desired format and depth. Choose examples that reflect the kinds of questions users actually ask. Avoid overloading the prompt with too many examples, as this consumes context budget without proportional benefit.

## Output Format
Specify the expected output structure. If the answer should include source references, state the format explicitly, such as "cite the source number in square brackets after each claim." Consistent formatting makes downstream parsing and citation rendering more reliable.

## Prompt Testing
Test prompts against a representative set of questions before deployment. Include questions that should return no answer to verify the fallback behavior. Track changes to prompts alongside evaluation metrics so regressions can be identified and corrected.

## Token Budget
Monitor the token count of system prompts and context blocks. Long prompts reduce the space available for the model response and increase latency. Trim unnecessary boilerplate and remove redundant instructions when the prompt grows beyond the model optimal range.
