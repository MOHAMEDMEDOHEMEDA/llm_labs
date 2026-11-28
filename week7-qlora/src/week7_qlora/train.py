"""Train and evaluate a 4-bit causal LM with loss on the category label only."""

from pathlib import Path

from week6_tuning.data import TRAIN, evaluate, examples, messages


def encode_example(tokenizer, ticket, label, max_tokens):
    prefix = tokenizer.apply_chat_template(
        messages(ticket), tokenize=True, add_generation_prompt=True
    )
    target = [*tokenizer.encode(label, add_special_tokens=False), tokenizer.eos_token_id]
    if len(prefix) + len(target) > max_tokens:
        raise ValueError("Example exceeds the context budget; increase --max-tokens.")
    return {"input_ids": prefix + target, "labels": [-100] * len(prefix) + target}


def run(base, output, epochs, max_tokens):
    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
        Trainer,
        TrainingArguments,
        set_seed,
    )

    if not torch.cuda.is_available():
        raise RuntimeError("Training needs a CUDA GPU with bitsandbytes support.")
    if Path(output).exists() and any(Path(output).iterdir()):
        raise ValueError("Choose an empty output directory.")
    set_seed(42)
    tokenizer = AutoTokenizer.from_pretrained(base)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    quantization = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=dtype,
    )
    model = AutoModelForCausalLM.from_pretrained(
        base,
        quantization_config=quantization,
        device_map={"": 0},
    )

    def predict(ticket):
        prefix = tokenizer.apply_chat_template(
            messages(ticket), tokenize=True, add_generation_prompt=True
        )
        ids = torch.tensor([prefix], device=model.device)
        with torch.inference_mode():
            result = model.generate(
                ids,
                attention_mask=torch.ones_like(ids),
                max_new_tokens=8,
                do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
            )
        return tokenizer.decode(result[0, len(prefix) :], skip_special_tokens=True)

    model.eval()
    baseline = evaluate(predict)
    model = get_peft_model(
        prepare_model_for_kbit_training(model),
        LoraConfig(r=8, lora_alpha=16, target_modules="all-linear", task_type="CAUSAL_LM"),
    )
    data = [encode_example(tokenizer, text, label, max_tokens) for text, label in examples(TRAIN)]
    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir=output,
            per_device_train_batch_size=1,
            gradient_accumulation_steps=4,
            num_train_epochs=epochs,
            learning_rate=2e-4,
            report_to="none",
            save_strategy="no",
            bf16=dtype == torch.bfloat16,
            fp16=dtype == torch.float16,
            seed=42,
        ),
        train_dataset=data,
    )
    trainer.train()
    model.save_pretrained(output)
    tokenizer.save_pretrained(output)
    model.eval()
    return {"baseline": baseline, "adapter": evaluate(predict)}
