FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/models \
    MEDIALOG_EMBEDDING_DEVICE=cpu

WORKDIR /app

COPY pyproject.toml ./

RUN mkdir medialog_prep \
 && touch medialog_prep/__init__.py \
 && pip install --index-url https://download.pytorch.org/whl/cpu torch \
 && pip install . \
 && pip uninstall --yes medialog-prep \
 && rm -rf medialog_prep

COPY medialog_prep ./medialog_prep

RUN pip install --no-deps .

EXPOSE 8081

CMD ["python", "-m", "medialog_prep.service"]
