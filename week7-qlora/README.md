# Week 7 · QLoRA on the same ticket-routing task

## What the course taught
A frozen 4-bit base model can learn a task through small trainable low-rank adapters. The lab loads an instruction-tuned model in NF4 and attaches LoRA to its linear layers.

## What I changed and why
Use the same training split and evaluator as Week 6. Score the base before training and the adapter afterward. Only label and end-token positions contribute to loss. Examples exceeding the context budget raise an error so truncation cannot erase the target.

On a supported NVIDIA CUDA machine, from the repository root:

    uv sync
    uv pip install -r week7-qlora/requirements-gpu.txt
    .venv/bin/python -m week7_qlora --output output/ticket-adapter

Use --model for another chat-template causal LM, --epochs for the training budget, and --max-tokens for the per-example limit. The command downloads weights on first use, saves the adapter and tokenizer, and prints both evaluation reports. Use an empty output directory.

## Limits
GPU packages are installed separately from CPU CI. The default model is Qwen2.5-0.5B-Instruct. The six-item holdout is too small to estimate production accuracy. Local API cost is $0. Rented GPU cost equals elapsed hours times the machine rate. Adapter weights and training results require a live GPU run.

## What I'd do next
Repeat the comparison over several seeds and a larger held-out set. [PEFT quantization guide](https://huggingface.co/docs/peft/developer_guides/quantization)
