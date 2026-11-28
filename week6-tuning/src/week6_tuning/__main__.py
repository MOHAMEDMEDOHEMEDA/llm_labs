import argparse
import io
import json
from pathlib import Path

from .data import evaluate, messages, training_jsonl


def submit(client, model):
    payload = io.BytesIO(training_jsonl().encode())
    payload.name = "tickets.jsonl"
    upload = client.files.create(file=payload, purpose="fine-tune")
    return client.fine_tuning.jobs.create(
        training_file=upload.id, model=model, method={"type": "supervised"}
    ).id


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("export").add_argument("path", type=Path)
    commands.add_parser("submit").add_argument("model")
    commands.add_parser("status").add_argument("job_id")
    commands.add_parser("evaluate").add_argument("model")
    args = parser.parse_args()
    if args.action == "export":
        args.path.write_text(training_jsonl(), encoding="utf-8")
        return
    from dotenv import load_dotenv
    from openai import OpenAI

    load_dotenv()
    try:
        with OpenAI(timeout=60, max_retries=0) as client:
            if args.action == "submit":
                print(submit(client, args.model))
            elif args.action == "status":
                job = client.fine_tuning.jobs.retrieve(args.job_id)
                print(job.status, job.fine_tuned_model or "", job.error or "")
            else:

                def predict(ticket):
                    reply = client.chat.completions.create(
                        model=args.model, messages=messages(ticket)
                    )
                    return reply.choices[0].message.content or ""

                print(json.dumps(evaluate(predict), indent=2))
    except Exception as exc:
        parser.exit(1, f"Provider request failed: {exc}\n")


if __name__ == "__main__":
    main()
