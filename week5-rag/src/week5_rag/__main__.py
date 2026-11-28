import argparse
import asyncio
import json

from labkit.chat_json import ask_json

from .search import HANDBOOK, Index, citation, load_folder


async def answer(index, question, generate=ask_json):
    chunks = {key: index.chunks[key] for key in index.search(question)}
    if not chunks:
        return None
    choice = await generate(
        'Answer with {"source": chunk_id, "quote": exact passage} or {} if unsupported.',
        {"question": question, "chunks": chunks},
    )
    return citation(chunks, choice)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--folder")
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    try:
        index = Index(load_folder(args.folder) if args.folder else HANDBOOK)
        result = (
            asyncio.run(answer(index, args.question))
            if args.generate
            else {key: index.chunks[key] for key in index.search(args.question)}
        )
    except Exception as exc:
        parser.exit(1, f"RAG request failed: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
