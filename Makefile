SHELL := /bin/bash

ifneq (,$(wildcard .env))
include .env
export
endif

VENV := .venv
PY := $(VENV)/bin/python
PYTHON311 ?= /opt/homebrew/bin/python3.11
IMAGE ?= embedder:latest
PORT ?= 8081

.DEFAULT_GOAL := help

.PHONY: help env venv lint test check serve openapi image run release

help:
	@echo "Окружение"
	@echo "  make env       создать .env из .env.example"
	@echo "  make venv      создать .venv и поставить зависимости"
	@echo
	@echo "Разработка"
	@echo "  make lint      ruff + mypy"
	@echo "  make test      pytest"
	@echo "  make check     lint + test"
	@echo "  make release v=1.2.3   тег v1.2.3 с актуального main: образ и релиз на GitHub"
	@echo "  make serve     сервис локально, порт $(PORT), модель из EMBEDDER_MODEL"
	@echo "  make openapi   пересобрать openapi.json из кода"
	@echo
	@echo "Образ"
	@echo "  make image     собрать $(IMAGE)"
	@echo "  make run       запустить образ, кеш моделей в томе embedder-models"

env:
	@test -f .env && echo ".env уже существует, ничего не делаю" || { cp .env.example .env; echo ".env создан из .env.example"; }

venv:
	$(PYTHON311) -m venv $(VENV)
	$(VENV)/bin/pip install --quiet --upgrade pip
	$(VENV)/bin/pip install --quiet -e '.[dev]'

lint:
	$(VENV)/bin/ruff check .
	$(VENV)/bin/mypy

test:
	$(VENV)/bin/pytest -q

check: lint test

serve:
	$(PY) -m embedder.service

openapi:
	$(PY) -m embedder.service --openapi openapi.json

image:
	docker build -t $(IMAGE) .

run:
	docker run --rm -p $(PORT):8081 -e EMBEDDER_MODEL -v embedder-models:/models $(IMAGE)

release:
	@test -n "$(v)" || { echo "укажите версию: make release v=1.2.3"; exit 1; }
	./scripts/release.sh "$(v)"
