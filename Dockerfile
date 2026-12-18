# Container for the CrewAI REST API (api/main.py).
# Build:  docker build -t crewai-api .
# Run:    docker run -p 8000:8000 -e OPENAI_API_KEY=sk-... -e API_TOKEN=secret crewai-api
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    CREWAI_DISABLE_TELEMETRY=true

WORKDIR /app

# Install dependencies first so this layer is cached between code changes.
COPY api/requirements.txt api/requirements.txt
RUN pip install -r api/requirements.txt

COPY src/ src/
COPY api/ api/

# Run as a non-root user (Hugging Face Spaces expects uid 1000).
RUN useradd --create-home --uid 1000 appuser
USER appuser

# Render and most hosts pass the port in $PORT.
EXPOSE 8000
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
