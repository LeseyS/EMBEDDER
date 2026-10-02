from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from embedder import embedding
from embedder.embedding import DEFAULT_BATCH_SIZE, Embedder
from embedder.service import main

if TYPE_CHECKING:
    from collections.abc import Sequence


class SilentModel:
    def __init__(self, width: int) -> None:
        self.width = width
        self.encoded: list[list[str]] = []

    def get_sentence_embedding_dimension(self) -> int | None:
        return None

    def encode(self, texts: Sequence[str], **_: object) -> list[list[float]]:
        self.encoded.append(list(texts))

        return [[0.5] * self.width for _ in texts]


@pytest.mark.parametrize("value", [None, "", "   "], ids=["unset", "empty", "blank"])
def test_model_is_required(monkeypatch: pytest.MonkeyPatch, value: str | None) -> None:
    if value is None:
        monkeypatch.delenv("EMBEDDER_MODEL", raising=False)
    else:
        monkeypatch.setenv("EMBEDDER_MODEL", value)

    with pytest.raises(ValueError, match="EMBEDDER_MODEL is not set"):
        Embedder.from_env()


def test_settings_come_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EMBEDDER_MODEL", "some/model")
    monkeypatch.setenv("EMBEDDER_DEVICE", "cpu")
    monkeypatch.setenv("EMBEDDER_BATCH", "8")

    assert Embedder.from_env() == Embedder(model="some/model", device="cpu", batch=8)


@pytest.mark.parametrize("value", [None, ""], ids=["unset", "empty"])
def test_batch_falls_back_to_default(monkeypatch: pytest.MonkeyPatch, value: str | None) -> None:
    monkeypatch.setenv("EMBEDDER_MODEL", "some/model")
    monkeypatch.setenv("EMBEDDER_DEVICE", "cpu")
    if value is None:
        monkeypatch.delenv("EMBEDDER_BATCH", raising=False)
    else:
        monkeypatch.setenv("EMBEDDER_BATCH", value)

    assert Embedder.from_env().batch == DEFAULT_BATCH_SIZE


def test_service_refuses_to_start_without_model(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("EMBEDDER_MODEL", raising=False)

    with pytest.raises(SystemExit) as stopped:
        main([])

    assert stopped.value.code == 2
    assert "EMBEDDER_MODEL is not set" in capsys.readouterr().err


def test_dimension_is_probed_once_when_model_does_not_report_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    model = SilentModel(width=7)
    monkeypatch.setattr(embedding, "_load", lambda *_: model)
    engine = Embedder(model="silent/model", device="cpu", batch=1)

    assert engine.dimension == 7
    assert engine.dimension == 7
    assert model.encoded == [[embedding.DIMENSION_PROBE]]
