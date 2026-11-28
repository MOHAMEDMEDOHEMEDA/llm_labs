# Week 6 · Hosted supervised fine-tuning for ticket routing

## What the course taught
Supervised fine-tuning learns a desired response format from labeled examples. Here the target is one of three support queues. Use the same six held-out tickets to compare the starting model with the trained model.

## What I changed and why
Twelve original fictional tickets form the training split. Six separate tickets stay local for evaluation. The evaluator includes each prediction so that a formatting failure or a confused category is visible.

    uv run python -m week6_tuning export tickets.jsonl
    uv run python -m week6_tuning evaluate BASE_MODEL
    uv run python -m week6_tuning submit BASE_MODEL
    uv run python -m week6_tuning status JOB_ID
    uv run python -m week6_tuning evaluate FINE_TUNED_MODEL

Replace the uppercase placeholders with provider IDs. Submit prints the job ID. Status reports the resulting model ID when training succeeds. Set OPENAI_API_KEY for provider operations. Only submit starts a training job. Check the provider dashboard before retrying an interrupted submission.

## Limits
OpenAI is winding down access to its fine-tuning platform. Submission requires an eligible existing account and an enabled base model. Export works offline. A six-ticket score moves by 16.7 percentage points per error and is a teaching metric. Export costs $0. Hosted cost is billed training tokens times the model's training rate, plus six short predictions per evaluated model. No paid run or measured improvement is claimed. [Provider pricing and availability](https://platform.openai.com/pricing)

## What I'd do next
Collect ambiguous tickets and compare a prompt-only baseline before expanding the training set.
