# Week 8 · Deployable support handbook agent

## What the course taught
An agent chooses its next action from the evidence it has collected. This read-only agent can search the Week 5 handbook, return a sourced excerpt, or hand the ticket to a person.

## What I changed and why
The service limits each ticket to three decisions. Duplicate searches, missing evidence and unsupported quotations trigger handoff. The response includes the source ID for an answered ticket. GET /health is independent of model availability.

    LAB_CHAT_PROVIDER=ollama LAB_CHAT_MODEL=llama3.2 uv run uvicorn week8_agent.service:app
    curl http://localhost:8000/health
    curl -X POST http://localhost:8000/answer -H 'Content-Type: application/json' -d '{"question":"When does a password reset link expire?"}'

Pull the model into Ollama before using the local example. For container deployment, build from the repository root. Use an enabled cloud provider and model in the environment file, since localhost inside the container points at the container itself.

    docker build -f week8-agent/Dockerfile -t support-handbook .
    docker run --rm --env-file .env -p 127.0.0.1:8000:8000 support-handbook

Set LAB_CHAT_PROVIDER, LAB_CHAT_MODEL and the matching provider key. The Dockerfile-specific ignore file excludes the environment file from the build context.

## Limits
This lab uses a fixed in-memory handbook. Handoff is a response status. An external ticket system would need to consume it. The demo has no authentication or tenant isolation. Use private ingress for a deployment. Offline tests cost $0. A live request uses at most three model calls, each allowing one transient-error retry.

## What I'd do next
Track the fraction of handoffs and audit exact quotations for relevance before connecting a real support queue.
