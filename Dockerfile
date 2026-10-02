FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/models \
    EMBEDDER_DEVICE=cpu

WORKDIR /app

COPY pyproject.toml ./

RUN mkdir embedder \
 && touch embedder/__init__.py \
 && pip install --index-url https://download.pytorch.org/whl/cpu torch \
 && pip install . \
 && pip uninstall --yes embedder \
 && rm -rf embedder

COPY embedder ./embedder

RUN pip install --no-deps .

EXPOSE 8081

CMD ["python", "-m", "embedder.service"]
