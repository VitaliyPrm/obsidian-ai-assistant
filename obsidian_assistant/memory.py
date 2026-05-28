from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from .config import AppConfig
from .models import EmbeddingAdapter
from .obsidian import ObsidianVault

if TYPE_CHECKING:
    from .storage import EncryptedMemoryStore


@dataclass
class SearchFilters:
    """Фильтры для расширенного поиска по памяти."""

    block: str | None = None
    theme: str | None = None
    title_contains: str | None = None
    content_contains: str | None = None

    def is_empty(self) -> bool:
        return all(
            v is None
            for v in (
                self.block,
                self.theme,
                self.title_contains,
                self.content_contains,
            )
        )


@dataclass
class MemoryEntry:
    block: str
    theme: str
    title: str
    path: Path
    content: str
    embedding: list[float] | None = None

    def to_dict(self) -> dict[str, object]:
        return {
            "block": self.block,
            "theme": self.theme,
            "title": self.title,
            "path": self.path.as_posix(),
            "content": self.content,
            "embedding": self.embedding,
        }

    @classmethod
    def from_dict(cls, raw: dict[str, object]) -> "MemoryEntry":
        embedding_raw = raw.get("embedding")
        embedding: list[float] | None = None
        if isinstance(embedding_raw, list):
            embedding = embedding_raw

        return cls(
            block=str(raw.get("block", "default")),
            theme=str(raw.get("theme", "general")),
            title=str(raw.get("title", "")),
            path=Path(str(raw.get("path", ""))),
            content=str(raw.get("content", "")),
            embedding=embedding,
        )


class MemoryManager:
    def __init__(
        self,
        vault: ObsidianVault,
        config: AppConfig,
        embeddings: EmbeddingAdapter,
        store: "EncryptedMemoryStore" | None = None,
    ) -> None:
        self.vault = vault
        self.config = config
        self.embeddings = embeddings
        self.store = store
        self.index: list[MemoryEntry] = []
        self._load_cached_index()

    def _load_cached_index(self) -> None:
        if not self.store:
            return
        data = self.store.load()
        entries = data.get("entries")
        if not entries:
            return
        self.index = [MemoryEntry.from_dict(item) for item in entries]

    def collect_memory_notes(self) -> list[MemoryEntry]:
        notes = []
        for path in self.vault.list_notes():
            if self.vault.memory_root.name not in path.parts:
                continue
            content = self.vault.read_note(path)
            metadata, body = self._parse_frontmatter(content)
            block = metadata.get("block", "default")
            theme = metadata.get("theme", "general")
            title = metadata.get("title", path.stem)
            notes.append(
                MemoryEntry(
                    block=block,
                    theme=theme,
                    title=title,
                    path=path.relative_to(self.vault.vault_path),
                    content=body.strip(),
                )
            )
        return notes

    def build_index(self, force: bool = False) -> None:
        if self.index and not force:
            return
        self.index = self.collect_memory_notes()
        if not self.index:
            return
        texts = [entry.content for entry in self.index]
        embeddings = self.embeddings.embed(texts)
        for entry, vector in zip(self.index, embeddings):
            entry.embedding = vector

    def sync(self) -> None:
        self.build_index(force=True)
        if self.store:
            self.store.save(self.to_dict())

    def add_memory(self, block: str, theme: str, title: str, content: str) -> Path:
        note_path = self.vault.create_memory_note(block, theme, title, content)
        self.sync()
        return note_path

    def search(
        self,
        query: str,
        top_k: int = 5,
        filters: SearchFilters | None = None,
    ) -> list[MemoryEntry]:
        if not self.index:
            self.build_index(force=True)
        query_vector = np.array(self.embeddings.embed([query])[0], dtype=float)
        candidates: list[tuple[float, MemoryEntry]] = []
        for entry in self.index:
            if entry.embedding is None:
                continue
            if filters and not self._matches_filters(entry, filters):
                continue
            vector = np.array(entry.embedding, dtype=float)
            score = self._cosine_similarity(query_vector, vector)
            candidates.append((score, entry))
        candidates.sort(key=lambda item: item[0], reverse=True)
        return [entry for _, entry in candidates[:top_k]]

    def _matches_filters(self, entry: MemoryEntry, filters: SearchFilters) -> bool:
        if filters.block and filters.block.lower() != entry.block.lower():
            return False
        if filters.theme and filters.theme.lower() != entry.theme.lower():
            return False
        if (
            filters.title_contains
            and filters.title_contains.lower() not in entry.title.lower()
        ):
            return False
        if (
            filters.content_contains
            and filters.content_contains.lower() not in entry.content.lower()
        ):
            return False
        return True

    def list_blocks(self) -> dict[str, set[str]]:
        result: dict[str, set[str]] = {}
        for entry in self.index:
            result.setdefault(entry.block, set()).add(entry.theme)
        return result

    def to_dict(self) -> dict[str, object]:
        return {
            "entries": [entry.to_dict() for entry in self.index],
            "vault_path": str(self.config.vault_path),
            "language": self.config.language,
        }

    def _parse_frontmatter(self, content: str) -> tuple[dict[str, str], str]:
        lines = content.splitlines()
        metadata: dict[str, str] = {}
        if len(lines) >= 3 and lines[0].strip() == "---":
            end_idx = 1
            while end_idx < len(lines) and lines[end_idx].strip() != "---":
                line = lines[end_idx].strip()
                if ":" in line:
                    key, value = line.split(":", 1)
                    metadata[key.strip()] = value.strip()
                end_idx += 1
            body = "\n".join(lines[end_idx + 1 :])
            return metadata, body
        return metadata, content

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
            return 0.0
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
