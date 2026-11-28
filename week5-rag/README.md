# Week 5 · Answering questions from a support handbook

## What the course taught
RAG gives a generator access to evidence retrieved at request time. Here the evidence is a small, fictional support handbook. You can also index a directory of Markdown files.

## What I changed and why
Paragraphs are split into capped word chunks. Sparse TF-IDF embeddings and cosine similarity give an inspectable CPU baseline. The generator may return one exact quote and its chunk ID. The application checks both against the retrieved evidence and returns null when the check fails.

    uv run python -m week5_rag "How long does a password reset link last?"
    uv run python -m week5_rag "What is the refund policy?" --folder ./handbook --generate

For generation, configure LAB_CHAT_PROVIDER and LAB_CHAT_MODEL in .env. The default provider is Ollama and its model must already be installed. The offline retrieval command uses the bundled handbook by default.

## Limits
A synonym with no shared terms can miss every passage. A valid quotation establishes provenance, while relevance still needs evaluation. The three retrieval checks each target one distinct document. Offline cost is $0 in API charges. Generation uses at most one logical chat request plus one transient-error retry.

## What I'd do next
Collect paraphrased questions and compare top-k retrieval against a dense embedding model before changing the index.
