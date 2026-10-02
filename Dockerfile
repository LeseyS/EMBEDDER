FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/models \
    MEDIALOG_EMBEDDING_DEVICE=cpu

WORKDIR /app

COPY pyproject.toml ./

RUN mkdir medialog_embedder \
 && touch medialog_embedder/__init__.py \
 && pip install --index-url https://download.pytorch.org/whl/cpu torch \
 && pip install . \
 && pip uninstall --yes medialog-embedder \
 && rm -rf medialog_embedder

COPY medialog_embedder ./medialog_embedder

RUN pip install --no-deps .

EXPOSE 8081

CMD ["python", "-m", "medialog_embedder.service"]
