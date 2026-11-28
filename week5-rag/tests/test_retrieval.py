import asyncio

from week5_rag.__main__ import answer
from week5_rag.search import HANDBOOK, Index


def test_top_result_and_abstention():
    index = Index(HANDBOOK)
    for question, expected in [("refund", "billing"), ("reset", "access"), ("offline", "sync")]:
        assert index.search(question, 1) == [expected + "#1"]
    assert index.search("dinosaurs") == []


def test_chunk_ids_and_evidence():
    index = Index({"doc": "first paragraph\n\nsecond part"}, chunk_words=1)
    assert index.search("second") == ["doc#3"]

    async def generate(instruction, payload):
        return {"source": "doc#3", "quote": "invented"}

    assert asyncio.run(answer(index, "second", generate)) is None
