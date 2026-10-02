from __future__ import annotations

import functools
import os
import threading
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from sentence_transformers import SentenceTransformer

DEFAULT_BATCH_SIZE = 16
DIMENSION_PROBE = "dimension probe"

_guard = threading.Lock()


def model_name() -> str:
    name = os.environ.get("EMBEDDER_MODEL", "").strip()
    if not name:
        raise ValueError("EMBEDDER_MODEL is not set")

    return name


def batch_size() -> int:
    return int(os.environ.get("EMBEDDER_BATCH") or DEFAULT_BATCH_SIZE)


def device_name() -> str | None:
    return os.environ.get("EMBEDDER_DEVICE") or None


def pick_device() -> str:
    import torch

    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"

    return "cpu"


@functools.lru_cache(maxsize=2)
def _load(model: str, device: str) -> SentenceTransformer:
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model, device=device)


@dataclass(frozen=True)
class Embedder:
    model: str
    device: str
    batch: int

    @classmethod
    def from_env(cls) -> Embedder:
        return cls(
            model=model_name(),
            device=device_name() or pick_device(),
            batch=batch_size(),
        )

    @functools.cached_property
    def dimension(self) -> int:
        with _guard:
            model = _load(self.model, self.device)
        read = getattr(model, "get_embedding_dimension", model.get_sentence_embedding_dimension)
        reported = read()

        if reported is not None:
            return int(reported)

        return len(self.encode([DIMENSION_PROBE])[0])

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []

        with _guard:
            vectors = _load(self.model, self.device).encode(
                list(texts),
                batch_size=self.batch,
                normalize_embeddings=True,
                show_progress_bar=False,
                convert_to_numpy=True,
            )

        return [[float(value) for value in vector] for vector in vectors]
