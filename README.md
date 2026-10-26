# EMBEDDER

Сервис эмбеддингов: принимает тексты, отдаёт нормализованные векторы. Модель —
любая из sentence-transformers, выбирается при запуске.

## Ручки

| | |
|---|---|
| `POST /embed` | `{"texts": [...]}` → `{"model", "dimension", "vectors"}`, от 1 до 64 строк |
| `GET /health` | `{"status", "model", "device", "dimension"}` |

Полный контракт — [openapi.json](openapi.json).

## Запуск

```bash
make venv
EMBEDDER_MODEL=<имя модели> make serve
```

Без `EMBEDDER_MODEL` сервис не стартует. Первый запуск скачивает модель с HuggingFace.

В докере, с кешем моделей в именованном томе:

```bash
make image
EMBEDDER_MODEL=<имя модели> make run
```

Готовые образы — `ghcr.io/leseys/embedder:<версия>`, версии — в Releases на GitHub.
Запускать стоит прибитую версию, а не `latest`: векторы разных версий могут быть несравнимы.
Новая версия выпускается тегом: `make release v=1.2.3` с актуального `main`.

Остальные настройки и правила разработки — в [CLAUDE.md](CLAUDE.md).
