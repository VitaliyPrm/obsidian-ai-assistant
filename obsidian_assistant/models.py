from __future__ import annotations

import importlib
import shlex
import subprocess
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Sequence, Any

if TYPE_CHECKING:
    from .config import AppConfig

from sentence_transformers import SentenceTransformer

try:
    import openai
except ImportError:  # pragma: no cover
    openai = None  # type: ignore


class EmbeddingAdapter(ABC):
    @abstractmethod
    def embed(self, texts: Sequence[str]) -> list[list[float]]: ...


class OpenAIEmbeddingAdapter(EmbeddingAdapter):
    def __init__(self, model_name: str) -> None:
        if openai is None:
            raise RuntimeError(
                "openai package is required for OpenAI embedding backend"
            )
        self.model_name = model_name

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        client = openai.OpenAI()  # type: ignore
        response = client.embeddings.create(model=self.model_name, input=list(texts))
        return [item.embedding for item in response.data]


class LocalEmbeddingAdapter(EmbeddingAdapter):
    def __init__(self, model_name: str) -> None:
        self.model = SentenceTransformer(model_name)

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        return self.model.encode(list(texts), show_progress_bar=False).tolist()


class CustomEmbeddingAdapter(EmbeddingAdapter):
    def __init__(self, adapter: EmbeddingAdapter) -> None:
        self.adapter = adapter

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        return self.adapter.embed(texts)


class TextModelAdapter(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs: object) -> str: ...


class OpenAITextModelAdapter(TextModelAdapter):
    def __init__(self, model_name: str) -> None:
        if openai is None:
            raise RuntimeError("openai package is required for OpenAI text backend")
        self.model_name = model_name

    def generate(self, prompt: str, **kwargs: object) -> str:
        client = openai.OpenAI()  # type: ignore
        response = client.chat.completions.create(  # type: ignore
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            **kwargs,
        )
        return response.choices[0].message.content.strip()


class LocalTextModelAdapter(TextModelAdapter):
    def __init__(self, command: str | None = None) -> None:
        self.command = command

    def generate(self, prompt: str, **kwargs: object) -> str:
        if not self.command:
            raise RuntimeError(
                "Local model command is not configured. Set LOCAL_MODEL_CMD or use a custom adapter."
            )

        process = subprocess.run(
            shlex.split(self.command),
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if process.returncode != 0:
            raise RuntimeError(
                f"Local model command failed: {process.stderr.decode('utf-8').strip()}"
            )
        return process.stdout.decode("utf-8").strip()


class CustomTextModelAdapter(TextModelAdapter):
    def __init__(self, adapter: TextModelAdapter) -> None:
        self.adapter = adapter

    def generate(self, prompt: str, **kwargs: object) -> str:
        return self.adapter.generate(prompt, **kwargs)


def import_class(path: str) -> type[Any]:
    module_name, class_name = path.split(":", 1)
    module = importlib.import_module(module_name)
    return getattr(module, class_name)


def get_embeddings_adapter(config: AppConfig) -> EmbeddingAdapter:
    if config.embedding_adapter_path:
        adapter_class = import_class(config.embedding_adapter_path)
        return CustomEmbeddingAdapter(adapter_class(config))
    if config.model_backend == "local":
        return LocalEmbeddingAdapter(config.embeddings_model)
    return OpenAIEmbeddingAdapter(config.embeddings_model)


def get_text_model_adapter(config: AppConfig) -> TextModelAdapter:
    if config.text_model_adapter_path:
        adapter_class = import_class(config.text_model_adapter_path)
        return CustomTextModelAdapter(adapter_class(config))
    if config.model_backend == "local":
        return LocalTextModelAdapter(command=config.local_model_cmd)
    return OpenAITextModelAdapter(config.model_name)
