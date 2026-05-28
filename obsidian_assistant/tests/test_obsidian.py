# -*- coding: utf-8 -*-
"""Tests for Obsidian vault module."""

from pathlib import Path

import pytest

from obsidian_assistant.obsidian import ObsidianVault, VaultError


class TestObsidianVault:
    """Tests for ObsidianVault class."""

    @pytest.fixture
    def temp_vault(self, tmp_path):
        """Create temporary vault directory."""
        vault = tmp_path / "vault"
        vault.mkdir()
        return vault

    def test_vault_creation(self, tmp_path):
        """Test vault is created from existing directory."""
        vault = tmp_path / "vault"
        vault.mkdir()

        obsidian = ObsidianVault(vault)
        assert obsidian.vault_path == vault.resolve()
        assert obsidian.memory_root == vault.resolve() / "AI-Memory"

    def test_vault_nonexistent(self, tmp_path):
        """Test raises error for nonexistent path."""
        with pytest.raises(VaultError):
            ObsidianVault(tmp_path / "nonexistent")

    def test_vault_custom_memory_root(self, tmp_path):
        """Test custom memory root."""
        vault = tmp_path / "vault"
        vault.mkdir()
        custom_root = tmp_path / "custom"

        obsidian = ObsidianVault(vault, custom_root)
        assert obsidian.memory_root == custom_root.resolve()

    def test_list_notes(self, tmp_path):
        """Test listing notes."""
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "note1.md").write_text("# Note 1", encoding="utf-8")
        (vault / "note2.md").write_text("# Note 2", encoding="utf-8")

        # Create .obsidian dir
        obsidian_dir = vault / ".obsidian"
        obsidian_dir.mkdir()
        (obsidian_dir / "settings.json").write_text("{}", encoding="utf-8")

        obsidian = ObsidianVault(vault)
        notes = obsidian.list_notes()

        assert len(notes) == 2
        assert all(note.suffix == ".md" for note in notes)

    def test_list_notes_skips_obsidian(self, tmp_path):
        """Test that .obsidian folder is skipped."""
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "note.md").write_text("# Note", encoding="utf-8")

        obsidian_dir = vault / ".obsidian"
        obsidian_dir.mkdir()
        (obsidian_dir / "settings.md").write_text("# Settings", encoding="utf-8")

        obsidian = ObsidianVault(vault)
        notes = obsidian.list_notes()

        assert len(notes) == 1
        assert notes[0].name == "note.md"

    def test_read_note(self, tmp_path):
        """Test reading note content."""
        vault = tmp_path / "vault"
        vault.mkdir()
        content = "# Test Note\n\nContent here."
        (vault / "note.md").write_text(content, encoding="utf-8")

        obsidian = ObsidianVault(vault)
        result = obsidian.read_note(Path("note.md"))

        assert result == content

    def test_read_note_not_found(self, tmp_path):
        """Test reading nonexistent note raises error."""
        vault = tmp_path / "vault"
        vault.mkdir()

        obsidian = ObsidianVault(vault)
        with pytest.raises(FileNotFoundError):
            obsidian.read_note(Path("nonexistent.md"))

    def test_write_note(self, tmp_path):
        """Test writing note."""
        vault = tmp_path / "vault"
        vault.mkdir()

        obsidian = ObsidianVault(vault)
        result = obsidian.write_note(Path("test.md"), "# Test")

        assert result.exists()
        assert result.read_text(encoding="utf-8") == "# Test"

    def test_create_memory_note(self, tmp_path):
        """Test creating memory note."""
        vault = tmp_path / "vault"
        vault.mkdir()

        obsidian = ObsidianVault(vault)
        result = obsidian.create_memory_note(
            block="Работа",
            theme="Идеи",
            title="Тестовая идея",
            text="Содержание идеи.",
        )

        assert result.exists()
        content = result.read_text(encoding="utf-8")
        assert "block: Работа" in content
        assert "theme: Идеи" in content
        assert "title: Тестовая идея" in content
        assert "Содержание идеи." in content

    def test_ensure_memory_root(self, tmp_path):
        """Test ensuring memory root exists."""
        vault = tmp_path / "vault"
        vault.mkdir()

        obsidian = ObsidianVault(vault)
        result = obsidian.ensure_memory_root()

        assert result.exists()
        assert result.is_dir()
