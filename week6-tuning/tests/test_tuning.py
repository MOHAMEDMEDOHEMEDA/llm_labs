import json
from unittest.mock import Mock

from week6_tuning.__main__ import submit
from week6_tuning.data import HOLDOUT, evaluate, examples, training_jsonl


def test_export_and_evaluation():
    rows = [json.loads(line)["messages"] for line in training_jsonl().splitlines()]
    assert len(rows) == len({row[1]["content"] for row in rows}) == 12
    held = dict(examples(HOLDOUT))
    assert not set(held).intersection(row[1]["content"] for row in rows)
    assert evaluate(held.__getitem__)["accuracy"] == 1
    assert evaluate(lambda _: "unknown")["accuracy"] == 0


def test_submit_uses_uploaded_file():
    client = Mock()
    client.files.create.return_value.id = "file-one"
    client.fine_tuning.jobs.create.return_value.id = "job-one"
    assert submit(client, "base") == "job-one"
    assert client.fine_tuning.jobs.create.call_args.kwargs["training_file"] == "file-one"
