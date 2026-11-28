# Rebuild the eight LLM labs

Start with one Python function that works without a model. By the last lesson you will have built a service that asks a model what to do, checks its evidence, and returns a result your iOS app could decode. Each lesson gives you a small input, a build sequence and an observable result. Use a separate practice folder so you can make mistakes without changing the reference implementation.

## Choose your starting point

| If you can already… | Try this next |
|---|---|
| Write Python functions but have never called an LLM | Do the setup and the first worked example below. |
| Call a model and print its reply | Build the validated two-call pipeline in week 1, then the tool loop in week 2. |
| Build a chatbot but struggle to tell whether its answer is right | Work through weeks 3–5. They check evidence, program behavior and retrieval respectively. |
| Build RAG but have never trained a model | Start at week 6. Use its data split for both weeks 6 and 7. |
| Build individual components | Rebuild week 8 using your own week 5 index. Then attempt the final challenge. |

For each lesson, read up to **Build it**, close the reference code, and write your version. Predict the result of **Check yourself** before running it. Open the linked implementation when a specific behavior surprises you. A working example tells you the code runs. A deliberately broken example tells you whether you understand why it works.

## Set up your workbench

Install Git, Python 3.11 or newer, and uv. On a Mac, week 4 also needs a C++ compiler from the Xcode Command Line Tools. Start in Terminal:

```bash
git clone https://github.com/MOHAMEDMEDOHEMEDA/llm_labs.git
cd llm_labs
uv sync --locked
uv run pytest -q
uv run python -m week5_rag "password reset"
```

The last command is a useful first success. It runs entirely on your CPU and prints a passage under `access#1` saying reset links expire in 15 minutes. Change the question to `dinosaurs` and expect an empty JSON object. You have just tested retrieval and its no-match behavior without an API key.

**What the tooling does.** `pyproject.toml` lists packages, test locations and lint settings. `uv.lock` records resolved dependencies. `uv sync` installs them in a project environment; `uv run` uses that environment. Under each week's `src/` is an importable Python package. Running `python -m week5_rag` executes its `__main__.py`. A notebook imports the same functions in cells. Restart the kernel and run all cells in order to expose hidden state.

**For your rebuild.** Keep a sibling directory outside the clone. You can run its scripts with the reference environment while learning, e.g. `uv run python ../my-labs/lesson1.py` from the repo root. Put your own functions in that directory. Run the reference and your implementation on the same inputs and compare their outputs.

| Operation | What you need |
|---|---|
| Unit tests, retrieval, JSONL export, walkthroughs with fake replies | Local Python environment. The initial dependency install needs internet. |
| Live chat or generation | A provider and a model that supports the requested feature. Copy `.env.example` to `.env` for local credentials. For Ollama, start the local service and pull the chosen model. |
| Optional audio transcription | Audio input, a Whisper model and the optional dependencies described in week 3. |
| Hosted fine-tuning | An eligible provider account and a supported base model. Submitting starts a billable job. |
| QLoRA training | Supported NVIDIA CUDA hardware and the separate GPU requirements in week 7. The masking exercise below runs on CPU. |
| Agent service | Uvicorn for local HTTP. Docker is needed only for the container exercise. |

## The first model call, taken apart

An LLM **tokenizer** converts text into integer IDs. A causal language model assigns scores to possible next tokens. A decoding rule selects one, appends it, and repeats until generation stops. During **inference**, the model's weights stay fixed. A **context window** limits how many tokens the model can use together. A conversation grows because your application sends earlier messages again. Streaming exposes pieces of a reply as they arrive. Collect the complete reply before parsing a JSON object.

In a chat request the **system message** gives instructions, the **user message** carries the task, and the **assistant message** is the model's reply. A **tool message** later carries an actual function result. A provider adapter handles URL, authentication and model selection. If you know Swift, think of the adapter as a concrete service behind a protocol and the validated output as a decoded DTO. The fact that a DTO decoded tells you its shape; a second check must establish whether its contents make sense.

Try this in a Python file. The function argument is dependency injection: you choose the model when calling the function. A fake permits a precise prediction.

```python
import asyncio
import json


async def classify(ticket, complete):
    messages = [
        {"role": "system", "content": 'Return JSON with a "label" of access, billing or sync.'},
        {"role": "user", "content": ticket},
    ]
    reply = json.loads(await complete(messages))
    if not isinstance(reply, dict) or reply.get("label") not in ("access", "billing", "sync"):
        raise ValueError("Unknown queue")
    return reply["label"]


async def fake(messages):
    assert messages[-1]["content"] == "I forgot my password"
    return '{"label":"access"}'


print(asyncio.run(classify("I forgot my password", fake)))
```

Expected output: `access`. Change the fake reply to `{"label":"sales"}` and predict where it fails. Then return `not JSON`: the failure moves earlier, to the parser. These are two distinct boundaries. For a live example of the final piece, read the short [shared JSON adapter](../labkit/chat_json.py). Follow the model name from the environment into the SDK request, and the reply text back into the JSON decoder.

**Python you will use repeatedly.** A normal `def` returns a value immediately. Calling an `async def` produces a coroutine; `await` waits for its result while other scheduled tasks can run. `asyncio.gather` lets independent I/O operations overlap. A semaphore limits how many are in flight. A dataclass groups application values such as a page and URL. A Pydantic model validates data arriving from outside your program. A context manager such as `with` or `async with` closes a file, database connection or HTTP client even when an operation raises.

## Week 1 · Write a brochure from a website

**Problem.** Given a homepage with links to Products, Careers and Privacy, write a brochure using relevant pages. The two decisions have different inputs. The selector sees possible links. The writer sees the text actually retrieved. If you send the writer a URL alone, the ordinary chat call has no page body to summarize.

**Work one input by hand.** Suppose the page is `https://acme.example/` and its HTML contains `<a href="/careers">Jobs</a>`. Resolve the address with `urljoin`; the candidate is now `https://acme.example/careers`. If the selector instead returns `https://acme.example/salaries`, discard it even if its JSON is valid. If the homepage, Jobs and Products contain 2, 8 and 20 tokens and the text budget is 12, the allocation is 2, 5 and 5. Funding the short source first leaves ten tokens to share between the remaining two.

**Build it.**

1. Save a small HTML string. Use BeautifulSoup to extract readable text and anchors. Resolve relative URLs. Filter off-site links, duplicates and irrelevant destinations. Test this without networking.
2. Define a Pydantic response holding a list of typed links. Give a fake selector the allowed candidates. Validate the JSON, then enforce membership in the offered set. This catches a different error from a missing or misspelled field.
3. Substitute an asynchronous HTTP client for the saved HTML. Respect the site's robots policy. Bound concurrency, set a timeout, and record individual page failures. One failed detail page can leave enough evidence to continue.
4. Count each page's tokens, allocate a share and truncate each page separately. Include a source heading for each passage. Reserve space for instructions and the answer when choosing the model's overall context budget.
5. Ask the writer to use the supplied passages, collect or stream its text and record pages used and usage. Estimate cost as input tokens × input rate plus output tokens × output rate, using consistent units. Missing usage should remain unknown.

**Check yourself.** Write three tests: an invented same-site URL is discarded, one failed detail page leaves the others available, and the budget allocator returns `[2, 5, 5]`. Then explain why a Pydantic-valid URL can still be a bad source. Read the [pipeline](../week1-brochure/src/week1_brochure/pipeline.py), [allocator](../week1-brochure/src/week1_brochure/budget.py) and [fetcher](../labkit/fetch.py) after trying them.

## Week 2 · Give a chat assistant tools

**Problem.** A passenger asks to book Paris. The model can infer the intent. The current fare, booking reference and state must come from the booking store.

**Trace one turn.** The model requests `get_ticket_price` with `{"destination_city":"Paris"}`. Your code parses the arguments, looks up the seeded fare of USD 899 and returns a tool result paired with the call ID. The model can now describe that fare. A separate `request_booking` call creates a pending row. A person pressing Confirm in Gradio invokes a database transition. A persuasive chat message has no authority to perform that transition.

**Build it.**

1. Start with a dictionary of fares and a function that normalizes city names. Replace it with SQLite once a lookup test passes. Use parameterized SQL and a transaction for a change in booking state.
2. Define one Pydantic argument class per tool. Generate the input schema from that class and use it again to validate incoming arguments. Map a tool name to a known handler in a registry.
3. Write a fake model with two scripted responses: first a tool request, then a sentence using the result. Preserve the assistant's tool request in history, execute it, and append the corresponding tool-result message before the next model call.
4. Handle malformed arguments and unknown tool names as explicit tool errors. Bound the feedback loop. FlightAI allows four tool rounds and then asks for a final answer with tools disabled.
5. Attach the loop to Gradio last. Keep the confirmation button wired directly to the store. Persist across callbacks with SQLite and use a fresh connection for each operation.

**Check yourself.** Request Paris for Sara twice in separate practice runs. The reference may generate different booking references. Assert the price and state instead of a particular reference. Confirm one booking twice and expect the second transition to fail. Try the offline [walkthrough](../week2-flightai/notebook.ipynb), then trace the [tool registry](../week2-flightai/src/week2_flightai/tools.py) and [conversation loop](../week2-flightai/src/week2_flightai/assistant.py).

## Week 3 · Turn a meeting into evidence-backed minutes

**Problem.** “Mona: I will send the budget on Friday.” A useful output has an owner, task, optional due date and supporting words. The model may produce a perfectly formatted action assigned to a person the transcript never mentions.

**Build it.**

1. Begin with a text transcript. Define an action with `owner`, `task`, `due` and `evidence`. Define separate records for decisions and the per-part summary.
2. Split by speaker lines. Retain a small overlap when it fits so an agreement spanning a boundary can survive. Long lines need their own split. This lab uses a character-based token estimate, so the budget is approximate.
3. Ask an open-weight model for one JSON response per part. Ollama serves a local model; the Hugging Face path calls a hosted model. If parsing or validation fails, include the validation problem in a bounded repair request. Keep track of parts that never succeed.
4. Normalize punctuation, spacing and case before looking up the quote. Check the named owner separately. Merge verified items across overlapping parts and put questionable ones in **Needs checking**. Review the source yourself when meaning matters: a real quotation can be attached to the wrong interpretation.
5. Add audio only after text works. Whisper performs automatic speech recognition; its transcript becomes the input to the same minutes pipeline. An incorrect transcription can propagate into a perfectly matched quotation.

**Check yourself.** Keep the quote “I will send the budget on Friday” and change the owner to “Tarek”, who never appears. Expect the owner check to flag it. Then keep Mona and replace the quote with “I approved the budget yesterday”. Expect a quote failure. Explain what would happen if another participant named Tarek *did* appear elsewhere. Compare the [schemas](../week3-minutes/src/week3_minutes/models.py), [grounding checks](../week3-minutes/src/week3_minutes/grounding.py) and [sample transcript](../week3-minutes/samples/product-sync.txt).

## Week 4 · Measure a generated C++ port

**Problem.** A model produces C++ that is much faster than the original Python program. Did it solve the same problem? A program that returns the answer for one example instantly would win a timing contest on that example.

**Build it.**

1. Define a benchmark as a Python source file, a documented input format, a public example and independent check inputs. Run Python on each check input to obtain expected output. This is your reference implementation, sometimes called an oracle.
2. Give the model the source and public example. Extract the proposed C++ and compile it. Track compilation failure, runtime failure, timeout and wrong output separately. They call for different fixes.
3. Run each candidate with the same check inputs. An integer-overflow bug is especially instructive: Python integers can grow, whereas a fixed-width C++ integer has a limited range. Include an input that exercises that range.
4. Time only passing ports. Measure elapsed time in the parent process, repeat runs and use the median. Speedup equals Python seconds divided by C++ seconds on the same workload. If Python takes 2.4 s and C++ takes 0.3 s, report 8×.
5. Read the repository's limits before testing generated programs. The runner applies time and resource limits. For practice, use the supplied hand-written fixtures; arbitrary generated programs require a suitably isolated execution environment.

**Check yourself.** From the repo root run these two commands and identify the first failing input in the second report. Explain why `-O3` is used and why optimizations that change floating-point rules can invalidate an exact-output comparison. A leaderboard should tell you why a candidate failed as well as which candidate was fastest.

```bash
uv run python -m week4_codeport --benchmark max_subarray --cpp week4-codeport/tests/ports/max_subarray_good.cpp
uv run python -m week4_codeport --benchmark max_subarray --cpp week4-codeport/tests/ports/max_subarray_int32.cpp
```

Read the [benchmark definitions](../week4-codeport/src/week4_codeport/benchmarks/__init__.py), [evaluator](../week4-codeport/src/week4_codeport/evaluate.py) and [project notes](../week4-codeport/README.md).

## Week 5 · Build retrieval before generation

**Problem.** “When does a password reset link expire?” The answer depends on the support handbook. Retrieval-augmented generation (RAG) retrieves relevant text for the current question and supplies it as evidence to a model. Editing the handbook can change the answer at the next index build without changing model weights.

**Work the math by hand.** Use two chunks, “reset password” and “reset email”. Document frequency counts chunks containing a word. Here `df(reset)=2` and `df(password)=1`. The repo uses `idf = 1 + ln((1 + number_of_chunks) / (1 + df))`. The weights are 1 for “reset” and about 1.405 for “password”. Multiply each weight by the word's frequency in the chunk. Divide the vector by its length. For a one-word query “password”, cosine similarity to the first chunk is about 0.815 and to the second it is zero. You can now explain why the first chunk ranks higher.

**Build it.**

1. Split Markdown into paragraphs and long paragraphs into capped word chunks. Assign an ID such as `access#1`. Keep the original text for display and a tokenized version for scoring.
2. Lowercase, split into words and remove common words. Count frequencies and compute TF-IDF weights. Store each vector as a dictionary of nonzero weights. This is a sparse lexical representation. Dense learned embeddings are a possible extension when synonyms cause misses.
3. Normalize document and query vectors identically. Score their dot product, sort, keep the top k positive matches and define a stable tie-break. Handle an empty or unknown query without dividing by zero.
4. Send the retrieved chunks and IDs to the generator. Request an exact quote and its ID or an empty answer. Verify both against the passages you actually sent. A matching quote is evidence of provenance. Separately evaluate whether it answers the question.
5. Measure retrieval apart from generation. Label the relevant source for each of ten questions. With one relevant source per question, top-k hit rate is the fraction whose source appears in the first k results. Then inspect final answers for relevance and unsupported claims. Record no-match questions separately.

**Check yourself.** Run `uv run python -m week5_rag "refund"`, then try `"reimbursement"`. The built-in corpus contains the first term. Predict the second result before you inspect it. For a second test, supply a real source ID paired with invented text and ensure citation validation rejects it. Read the [index and citation checker](../week5-rag/src/week5_rag/search.py) and [generator](../week5-rag/src/week5_rag/__main__.py).

## Week 6 · Design a supervised fine-tuning experiment

**Problem.** Route each support ticket to exactly one queue: access, billing or sync. A changing handbook belongs naturally in retrieval. A stable output convention with representative labeled examples is a reasonable fine-tuning experiment. First establish how well the base model already performs.

**One training example, as one JSONL line:**

```json
{"messages":[{"role":"system","content":"Choose access, billing or sync."},{"role":"user","content":"My card was charged twice."},{"role":"assistant","content":"billing"}]}
```

JSONL is one complete JSON object per line. During supervised training the labeled response provides a target. At evaluation time the model sees the system and user messages; your scoring code retains the expected label. Accidentally including the expected assistant response in the evaluation prompt leaks the answer.

**Build it.**

1. Write distinct examples for each queue and separate training and held-out tickets before you tune anything. Keep near-duplicates together. The bundled exercise has 12 training tickets and six held-out tickets, two per queue.
2. Export only the training examples. Parse every line back and inspect its role order. Compare held-out ticket texts with the training inputs to catch an accidental overlap.
3. Score a baseline. Always predicting billing gets 2/6, roughly 33%. Then score the base model. Keep the question, expected label and actual prediction in the report.
4. For an eligible hosted account, upload the JSONL, start a job against a supported base model, save its job ID, and poll status. A job ID identifies the training operation; the finished model ID is the one used for inference. The repo includes offline export and mocked submission so this workflow can be learned without paying for training.
5. Compare the base and trained model on the same held-out tickets, prompt and scoring rule. Accuracy is correct predictions divided by all predictions. Look at *which* tickets changed. Reusing those six cases repeatedly to pick prompts turns them into a development set; reserve fresh cases for a final claim.

**Check yourself.** Run `uv run python -m week6_tuning export /tmp/tickets.jsonl`. Read line one. Which text is the training target? If one prediction changes from wrong to correct, accuracy moves by about 16.7 percentage points on this holdout. Explain why that result alone cannot establish broad improvement. See the [dataset and scorer](../week6-tuning/src/week6_tuning/data.py) and [hosted workflow](../week6-tuning/README.md).

## Week 7 · Understand what QLoRA actually trains

**Problem.** Adapt an open language model when GPU memory is limited. This experiment reuses week 6's task and scorer so you can compare the same behavior before and after training.

**Three ideas to separate.** Quantization stores a lower-precision representation of base weights. LoRA freezes the original weight matrix W and learns a small update represented by two narrower matrices: an output uses W plus a scaled product B × A. The rank r sets the inner dimension. For a 1,000 × 1,000 matrix and rank 8, the two trainable matrices contain 16,000 values instead of a million for a full update. QLoRA combines a quantized base with trainable adapters. Training still uses memory for activations, gradients on trainable parameters and optimizer state.

**Trace one training example.** Imagine the chat template turns the instructions and ticket into token IDs `[1, 2, 3]`. The queue label becomes `[8]` and the end token is `9`. The input is `[1, 2, 3, 8, 9]`. The labels are `[-100, -100, -100, 8, 9]`. The causal LM shifts targets internally and predicts the next token. Positions with target `-100` are ignored by the loss. The prompt still conditions the prediction. If the prompt and label together exceed your token budget, catch the problem before training.

**Build it.**

1. Implement this encoding using a fake tokenizer. Then inspect a real tokenizer's chat template: it formats role markers and the boundary where the assistant's answer begins.
2. Load a causal LM using Transformers and a bitsandbytes 4-bit configuration. The lab uses NF4 weights and double quantization of quantization constants. Compute dtype controls arithmetic precision separately from weight storage.
3. Evaluate the unadapted model first. Prepare it for k-bit training, then use PEFT to attach LoRA to linear layers. Rank controls the update's capacity; alpha scales it. Inspect trainable parameter counts before spending GPU time.
4. Train with Transformers Trainer. A learning rate controls update size. An epoch is one pass through the training data. Gradient accumulation combines several small batches before an optimizer step. In this lab batch size 1 and accumulation 4 yield four tickets per full update on one device.
5. Save the adapter and tokenizer, record the base-model identifier, and evaluate on the same holdout. Reusing an adapter requires its compatible base. Record runtime, hardware, input limits and scores so another person can interpret your result.

**Check yourself.** Complete [the CPU masking walkthrough](../week7-qlora/notebook.ipynb) and explain why replacing every label with `-100` removes the learning signal. Predict what changes when the maximum length is one token too short. On a supported GPU, follow the [training setup](../week7-qlora/README.md) and compare predictions, including examples that regressed. The [training loop](../week7-qlora/src/week7_qlora/train.py) is short enough to trace in one sitting.

## Week 8 · Serve a bounded agent over HTTP

**Problem.** A client sends one question. The service can search again, return a verified passage, or hand off. The model proposes an action on each turn. The application owns the evidence, allowed operations and stopping rule.

| Step | Model proposes | Application does |
|---|---|---|
| 1 | `{"search":"password"}` | Search the week 5 index and add matching passages to this request's evidence. |
| 2 | `{"source":"access#1","quote":"15 minutes"}` | Check that the source was retrieved and the quote occurs in it. Return an answered result. |
| Alternative | Repeats a search yielding no new evidence | Stop and return handoff. A request gets at most three model decisions. |

**Build it.**

1. Write an asynchronous `resolve(question, decide)` with an initially empty evidence dictionary. Inject two scripted decisions from the table. Test this function before running a server.
2. Add immediate handoff, unknown actions, repeated searches and a step budget. Keep the index reusable but evidence local to one request. Otherwise one client's result can influence another's answer.
3. Define a Pydantic request body. FastAPI validates it and maps your functions to routes. Uvicorn runs the ASGI app and accepts network connections. A health route can succeed even when model credentials are missing.
4. Start `uv run uvicorn week8_agent.service:app`. In a second terminal run `curl http://127.0.0.1:8000/health`. Expect `{"status":"ok"}`. Use the interactive API at `http://127.0.0.1:8000/docs` to try POST /answer. An empty or whitespace-only question should produce HTTP 422. With a valid question and no configured model, expect 503.
5. Package the same application with the supplied Dockerfile. The image contains code and dependencies; the running container receives environment variables and a port mapping. Container localhost refers to the container itself, which matters if Ollama runs on your host. Building an image and running it locally are steps you can verify independently of public hosting.

**Check yourself.** Send a quote before the first search and expect handoff. Simulate a provider outage and distinguish a 502 upstream error from a normal 200 handoff. Explain why “health passed” tells an iOS client less than a successful answered request. Compare the [service](../week8-agent/src/week8_agent/service.py), [HTTP tests](../week8-agent/tests/test_service.py) and [container instructions](../week8-agent/README.md).

## Debug a lab by finding the first wrong value

| Symptom | First value to inspect | Experiment |
|---|---|---|
| CLI cannot import a weekly package | Active interpreter and project directory | Run from the repo root using `uv run` after `uv sync --locked`. |
| Model returns prose or incomplete JSON | Raw reply, finish reason and response schema | Replace the provider with a valid fake reply, then a malformed one. Observe where each fails. |
| HTTP 401, 429 or timeout | Provider, model name, key presence and error code | 401 points to authentication. For 429 inspect quota and retry guidance. Bound transient retries and avoid automatically resubmitting a paid training job. |
| A brochure silently loses sources | Page fetch reports and tokens kept per source | Feed a short and a very long page together. Compare their allocations. |
| Tool loop repeats | Requested tool, validated arguments, call ID and returned tool message | Script a repeated request and count calls until the loop ends. |
| A RAG answer looks convincing but is wrong | Retrieved IDs first, then selected quote | Run retrieval alone. If the source is missing, changing the generation prompt will not supply it. |
| Training accuracy seems excellent | Evaluation message roles and split overlap | Inspect one held-out request before it reaches the model. Remove any label or near-duplicate leakage. |
| GPU memory is exhausted | Sequence length, batch size, base size and precision | Shorten the allowed sequence only if labels still fit. Keep batch size small and accumulate gradients. |

**Testing vocabulary.** A fixture supplies repeatable data such as a saved HTML page. A stub returns a scripted answer. A mock can also record whether a function was called with the right input. A unit test isolates one behavior such as quote checking. A contract test passes through the real adapter with a fake HTTP transport. An integration test connects pieces such as a store and tool handler. A live run adds a real external dependency and answers a different question about availability and model quality.

Use `uv run pytest week5-rag/tests -q` for fast feedback. Replace the path to focus on another week. Run `uv run ruff check .`, `uv run ruff format --check .` and `uv run pytest` before publishing. GitHub Actions runs the repository checks in a clean environment. Keep model names and keys in configuration, notebook outputs stripped, and usage reports free of secrets. The [project configuration](../pyproject.toml) and [CI workflow](../.github/workflows/ci.yml) show exactly what gets installed and checked.

## Final independent build · An assistant for your iOS students

Use an unfamiliar problem to test transfer. Write three short Markdown policies for a fictional Swift course: assignment deadlines, attendance and project submission. Start in an empty folder. Your first deliverable is a CLI that answers policy questions with a quote and source or returns handoff. Your second is an HTTP endpoint returning that same result.

1. **Before coding**, write six realistic questions, their expected sources and two additional questions the handbook cannot answer. Include a paraphrase with different vocabulary.
2. **Build the smallest vertical slice.** Parse one document, rank one chunk and return one source. Add the other documents, a fake model and quote validation. Write one test that fails when the generator invents a deadline.
3. **Add one tool.** Let a planner search again when it lacks evidence. Cap decisions, test a repeated search, and expose the endpoint. Use a real model only after scripted decisions pass.
4. **Evaluate.** Record retrieval hit rate on the six answerable questions, quote validity for returned answers, handoff behavior on the two unsupported questions, and one failure with its cause. Keep actual counts beside percentages.
5. **Test your training judgment.** Suppose you also want to classify incoming questions by topic. Define labels and a held-out set, score a constant baseline, then decide what evidence would justify a paid or GPU training run. The handbook itself should remain easy to update.
6. **Explain it without opening the repo.** Draw the path of one request, name the component responsible for each decision, demonstrate one failure your tests catch, and say which real-world behavior your tests still leave unmeasured.

You can call a lab independently rebuilt when you can start from its sample input, reproduce the expected behavior, deliberately trigger one failure, and explain the observed result using your own implementation.
