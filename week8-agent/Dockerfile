FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir uv
COPY . .
RUN uv sync --locked --no-dev --no-editable
USER 65534:65534
EXPOSE 8000
CMD ["/app/.venv/bin/uvicorn", "week8_agent.service:app", "--host", "0.0.0.0", "--port", "8000"]
