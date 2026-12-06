---
document_id: ai_finetuning_001
title: Fine-Tuning Strategies for LLMs
department: AI & ML
section: Fine-Tuning
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Fine-Tuning Strategies for LLMs

## When to Fine-Tune
Fine-tuning adapts a pre-trained model to a specific task or domain. It is appropriate when prompt engineering and retrieval augmentation are insufficient, when consistent output formatting is required at scale, or when the domain language differs significantly from general text. Fine-tuning is not a substitute for retrieval; it complements RAG by improving the model ability to work with retrieved context.

## Fine-Tuning vs RAG
Retrieval-augmented generation keeps knowledge external and updates it without retraining. Fine-tuning bakes behavior and style into the model weights. Use RAG when knowledge changes frequently. Use fine-tuning when the model needs to learn a consistent output format, domain-specific terminology, or reasoning patterns. The two approaches are complementary, not exclusive.

## Data Preparation
Prepare a training dataset of input-output pairs that reflect the target task. Each example should include the input prompt, the retrieved context if applicable, and the expected output. Clean and deduplicate the dataset. Remove examples with ambiguous or low-quality outputs. A smaller, high-quality dataset outperforms a larger, noisy one.

## Instruction Tuning
Instruction tuning fine-tunes the model on examples formatted as instructions and responses. This teaches the model to follow specific instruction patterns consistently. Format the training data to match the format used in production, including the same system prompt and context structure.

## Parameter-Efficient Methods
Parameter-efficient fine-tuning methods such as low-rank adaptation reduce the computational cost of fine-tuning by training only a small set of adapter parameters. This makes fine-tuning feasible on commodity hardware and reduces the risk of catastrophic forgetting, where the model loses general capabilities.

## Evaluation
Evaluate the fine-tuned model on a held-out test set that was not used during training. Compare against the base model on the same test set. Measure task-specific metrics such as answer accuracy, grounding rate, and format compliance. Fine-tuning should improve target metrics without degrading general performance.

## Catastrophic Forgetting
Fine-tuning can cause the model to forget general knowledge and capabilities. Mitigate this by mixing general-domain examples into the training data, using lower learning rates, and applying regularization. Monitor general benchmarks alongside task-specific metrics to detect forgetting.

## Deployment Considerations
Fine-tuned models require infrastructure to serve them. Consider the cost of hosting, latency requirements, and model versioning. Document the training data, hyperparameters, and evaluation results for each fine-tuned version. Maintain a rollback path to the base model in case of quality regressions.
