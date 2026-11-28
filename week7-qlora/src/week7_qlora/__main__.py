import argparse
import json

from .train import run


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--output", required=True)
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--max-tokens", type=int, default=256)
    args = parser.parse_args()
    if min(args.epochs, args.max_tokens) < 1:
        parser.error("Epochs and max-tokens must be positive.")
    try:
        print(json.dumps(run(args.model, args.output, args.epochs, args.max_tokens), indent=2))
    except Exception as exc:
        parser.exit(1, f"Training failed: {exc}\n")


if __name__ == "__main__":
    main()
