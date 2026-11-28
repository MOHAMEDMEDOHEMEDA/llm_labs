"""One bounded JSON response through a configured chat provider."""

import json
import os


async def ask_json(instruction, payload):
    from dotenv import load_dotenv

    from labkit.providers import client_for, get_provider

    load_dotenv()
    model = os.environ.get("LAB_CHAT_MODEL")
    if not model:
        raise ValueError("Set LAB_CHAT_MODEL to a model served by LAB_CHAT_PROVIDER.")
    provider = get_provider(os.environ.get("LAB_CHAT_PROVIDER", "ollama"))
    key = provider.api_key(os.environ)
    if not key:
        raise ValueError(provider.missing_key_message())
    async with client_for(provider, key, timeout=30, max_retries=1) as client:
        reply = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": instruction},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
            max_tokens=300,
            response_format={"type": "json_object"},
        )
    return json.loads(reply.choices[0].message.content or "{}")
