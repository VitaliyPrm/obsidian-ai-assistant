# -*- coding: utf-8 -*-
"""Tests for memory module."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from obsidian_assistant.memory import MemoryEntry, MemoryManager


class TestMemoryEntry:
    """Tests for MemoryEntry dataclass."""

    def test_to_dict(self):
        """Test serialization to dict."""
        entry = MemoryEntry(
            block="Работа",
            theme="Идеи",
            title="Тест",
            path=Path("test.md"),
            content="Content",
            embedding=[0.1, 0.2, 0.3],
        )
        result = entry.to_dict()

        assert result["block"] == "Работа"
        assert result["theme"] == "Идеи"
        assert result["title"] == "Тест"
        assert result["path"] == "test.md"
        assert result["content"] == "Content"
        assert result["embedding"] == [0.1, 0.2, 0.3]

    def test_from_dict(self):
        """Test deserialization from dict."""
        raw = {
            "block": "Работа",
            "theme": "Идеи",
            "title": "Тест",
            "path": "test.md",
            "content": "Content",
            "embedding": [0.1, 0.2, 0.3],
        }
        entry = MemoryEntry.from_dict(raw)

        assert entry.block == "Работа"
        assert entry.theme == "Идеи"
        assert entry.title == "Тест"
        assert entry.path == Path("test.md")
        assert entry.content == "Content"
        assert entry.embedding == [0.1, 0.2, 0.3]

    def test_from_dict_defaults(self):
        """Test deserialization with defaults."""
        raw = {}
        entry = MemoryEntry.from_dict(raw)

        assert entry.block == "default"
        assert entry.theme == "general"
        assert entry.title == ""
        assert entry.content == ""
        assert entry.embedding is None

    def test_from_dict_embedding_none(self):
        """Test that None embedding is preserved."""
        raw = {
            "block": "Test",
            "theme": "Test",
            "title": "Test",
            "path": "test.md",
            "content": "Test",
            "embedding": None,
        }
        entry = MemoryEntry.from_dict(raw)
        assert entry.embedding is None


class TestMemoryManager:
    """Tests for MemoryManager class."""

    @pytest.fixture
    def mock_vault(self, tmp_path):
        """Create mock vault."""
        vault = MagicMock()
        vault.vault_path = tmp_path
        vault.memory_root = tmp_path / "AI-Memory"
        vault.list_notes.return_value = []
        return vault

    @pytest.fixture
    def mock_config(self):
        """Create mock config."""
        config = MagicMock()
        config.vault_path = Path("/test")
        config.language = "multilingual"
        return config

    @pytest.fixture
    def mock_embeddings(self):
        """Create mock embeddings adapter."""
        embeddings = MagicMock()
        embeddings.embed.return_value = [[0.1, 0.2, 0.3]]
        return embeddings

    def test_init_no_store(self, mock_vault, mock_config, mock_embeddings):
        """Test initialization without store."""
        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)
        assert manager.index == []

    def test_collect_memory_notes(
        self, mock_vault, mock_config, mock_embeddings, tmp_path
    ):
        """Test collecting memory notes."""
        # Create test note
        note_path = tmp_path / "AI-Memory" / "test.md"
        note_path.parent.mkdir(parents=True, exist_ok=True)
        note_path.write_text(
            "---\nblock: Работа\ntheme: Идеи\ntitle: Тест\n---\n\nСодержание.",
            encoding="utf-8",
        )

        mock_vault.list_notes.return_value = [note_path]
        mock_vault.read_note.return_value = (
            "---\nblock: Работа\ntheme: Идеи\ntitle: Тест\n---\n\nСодержание."
        )

        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)
        notes = manager.collect_memory_notes()

        assert len(notes) == 1
        assert notes[0].block == "Работа"
        assert notes[0].theme == "Идеи"
        assert notes[0].content == "Содержание."

    def test_build_index(self, mock_vault, mock_config, mock_embeddings, tmp_path):
        """Test building index."""
        # Create a test note
        note_path = tmp_path / "AI-Memory" / "test.md"
        note_path.parent.mkdir(parents=True, exist_ok=True)
        note_path.write_text("---\nblock: Test\n---\n\nContent.", encoding="utf-8")

        mock_vault.list_notes.return_value = [note_path]
        mock_vault.read_note.return_value = "---\nblock: Test\n---\n\nContent."

        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)
        manager.build_index(force=True)

        mock_embeddings.embed.assert_called()
        assert manager.index[0].embedding == [0.1, 0.2, 0.3]

    def test_search(self, mock_vault, mock_config, mock_embeddings):
        """Test search functionality."""
        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)
        manager.index = [
            MemoryEntry(
                "block",
                "theme",
                "title1",
                Path("test1.md"),
                "content1",
                [1.0, 0.0, 0.0],
            ),
            MemoryEntry(
                "block",
                "theme",
                "title2",
                Path("test2.md"),
                "content2",
                [0.0, 1.0, 0.0],
            ),
        ]

        # Mock query embedding
        mock_embeddings.embed.return_value = [[1.0, 0.0, 0.0]]

        results = manager.search("query", top_k=2)

        assert len(results) == 2
        # First result should be more similar
        assert results[0].title == "title1"

    def test_list_blocks(self, mock_vault, mock_config, mock_embeddings):
        """Test listing blocks and themes."""
        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)
        manager.index = [
            MemoryEntry("Работа", "Идеи", "t1", Path("test1.md"), "c1"),
            MemoryEntry("Работа", "Планы", "t2", Path("test2.md"), "c2"),
            MemoryEntry("Личное", "Дневник", "t3", Path("test3.md"), "c3"),
        ]

        result = manager.list_blocks()

        assert "Работа" in result
        assert "Личное" in result
        assert result["Работа"] == {"Идеи", "Планы"}
        assert result["Личное"] == {"Дневник"}

    def test_to_dict(self, mock_vault, mock_config, mock_embeddings):
        """Test serialization."""
        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)
        manager.index = [
            MemoryEntry("block", "theme", "title", Path("test.md"), "content"),
        ]

        result = manager.to_dict()

        assert result["vault_path"] == str(mock_config.vault_path)
        assert result["language"] == mock_config.language
        assert len(result["entries"]) == 1

    def test_parse_frontmatter(self, mock_vault, mock_config, mock_embeddings):
        """Test frontmatter parsing."""
        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)

        content = "---\nblock: Работа\ntheme: Идеи\n---\n\nСодержание."
        metadata, body = manager._parse_frontmatter(content)

        assert metadata["block"] == "Работа"
        assert metadata["theme"] == "Идеи"
        assert body.strip() == "Содержание."

    def test_parse_frontmatter_no_frontmatter(
        self, mock_vault, mock_config, mock_embeddings
    ):
        """Test parsing content without frontmatter."""
        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)

        content = "Просто текст без frontmatter."
        metadata, body = manager._parse_frontmatter(content)

        assert metadata == {}
        assert body == content

    def test_cosine_similarity(self, mock_vault, mock_config, mock_embeddings):
        """Test cosine similarity calculation."""
        import numpy as np

        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)

        a = np.array([1.0, 0.0, 0.0])
        b = np.array([1.0, 0.0, 0.0])

        result = manager._cosine_similarity(a, b)
        assert result == 1.0

    def test_cosine_similarity_zero(self, mock_vault, mock_config, mock_embeddings):
        """Test cosine similarity with zero vectors."""
        import numpy as np

        manager = MemoryManager(mock_vault, mock_config, mock_embeddings)

        a = np.array([0.0, 0.0, 0.0])
        b = np.array([1.0, 0.0, 0.0])

        result = manager._cosine_similarity(a, b)
        assert result == 0.0
