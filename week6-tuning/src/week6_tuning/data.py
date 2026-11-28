"""Original synthetic support requests. Hold out entire intent examples before export."""

import json

SYSTEM = "Classify the support request. Reply with exactly one label: access, billing, or sync."
TRAIN = {
    "billing": [
        "Why did my renewal cost more?",
        "There are two charges on my card.",
        "Where can I get an invoice?",
        "I need a refund for the last payment.",
    ],
    "access": [
        "I forgot my password.",
        "I cannot sign in.",
        "My reset link has expired.",
        "The verification code was rejected.",
    ],
    "sync": [
        "My tablet shows yesterday's notes.",
        "Offline edits never appeared online.",
        "The upload queue is stuck.",
        "My devices show different lists.",
    ],
}
HOLDOUT = {
    "billing": ["I paid twice for one subscription.", "Please send my receipt."],
    "access": ["How do I recover my account?", "Login keeps rejecting my credentials."],
    "sync": ["Changes on my phone are missing on desktop.", "My notes stopped updating online."],
}


def messages(ticket):
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": ticket}]


def examples(dataset):
    for label, tickets in dataset.items():
        for ticket in tickets:
            yield ticket, label


def training_jsonl():
    return "".join(
        json.dumps({"messages": [*messages(ticket), {"role": "assistant", "content": label}]})
        + "\n"
        for ticket, label in examples(TRAIN)
    )


def evaluate(predict):
    rows = []
    for ticket, expected in examples(HOLDOUT):
        prediction = predict(ticket).strip().lower()
        rows.append({"ticket": ticket, "expected": expected, "prediction": prediction})
    return {
        "accuracy": sum(r["expected"] == r["prediction"] for r in rows) / len(rows),
        "examples": rows,
    }
