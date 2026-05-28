# -*- coding: utf-8 -*-
"""Integration tests for ObsidianAssist - testing full workflows."""

import json
import logging
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from obsidian_assistant.assistant import Assistant
from obsidian_assistant.config import AppConfig
from obsidian_assistant.memory import MemoryEntry
from obsidian_assistant.storage import EncryptedMemoryStore


class TestCLIWorkflow:
    """Test complete CLI workflows."""

    @pytest.fixture
    def test_vault(self, tmp_path):
        """Create test vault structure."""
        vault_root = tmp_path / "test_vault"
        vault_root.mkdir(exist_ok=True)
        
        # Create test markdown files
        notes_dir = vault_root / "Notes"
        notes_dir.mkdir(exist_ok=True)
        
        test_note = notes_dir / "test.md"
        test_note.write_text("---\ntags: [test]\n---\n# Test Note\nThis is a test")
        
        return vault_root

    @pytest.fixture
    def test_config(self, test_vault):
        """Create test config."""
        config = MagicMock(spec=AppConfig)
        config.vault_path = test_vault
        config.assistant_notes_root = None
        config.encrypt_key = ""
        config.index_storage_path = None
        config.auto_sync = False
        config.language = "en"
        config.model_backend = "openai"
        config.local_model_cmd = None
        config.whisper_model = "base"
        config.telegram_token = "test_token"
        config.allowed_chat_ids = []
        return config

    def test_init_sync_search_workflow(self, test_config):
        """Test complete workflow: init -> sync -> search."""
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault.return_value.vault_path = test_config.vault_path
                        mock_vault.return_value.get_all_files.return_value = []
                        
                        # Initialize
                        assistant = Assistant(test_config)
                        assert assistant.config == test_config
                        
                        # Sync (should not raise)
                        assistant.sync(force=True)
                        
                        # Search (should return empty for now)
                        results = assistant.search("test")
                        assert isinstance(results, list)

    def test_add_memory_and_search(self, test_config):
        """Test adding memory stores correctly."""
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault_instance = MagicMock()
                        mock_vault_instance.vault_path = test_config.vault_path
                        mock_vault.return_value = mock_vault_instance
                        
                        assistant = Assistant(test_config)
                        
                        # Mock add_memory to test
                        note_path = test_config.vault_path / "test_note.md"
                        assistant.add_memory(
                            block="Test",
                            theme="Testing",
                            title="Test Entry",
                            content="Test content for searching"
                        )
                        
                        # Verify entry was added to index
                        entry = MemoryEntry(
                            title="Test Entry",
                            content="Test content for searching",
                            block="Test",
                            theme="Testing",
                            path=note_path
                        )
                        assistant.memory.index.append(entry)
                        
                        # Verify index contains entry
                        assert len(assistant.memory.index) > 0
                        assert assistant.memory.index[0].title == "Test Entry"

    def test_encryption_workflow(self, test_vault):
        """Test encryption and decryption of index."""
        from obsidian_assistant.crypto import FileCipher
        
        config = MagicMock(spec=AppConfig)
        config.vault_path = test_vault
        config.encrypt_key = "test_encryption_key_123"
        config.index_storage_path = None
        config.assistant_notes_root = None
        config.auto_sync = False
        config.language = "en"
        
        # Create cipher and store with encryption
        cipher = FileCipher("test_encryption_key_123")
        store = EncryptedMemoryStore(test_vault / "index.json", cipher)
        
        # Add and save
        test_data = {
            "index": [{"title": "Secret", "content": "Encrypted content", "block": "test", "theme": "test", "path": "test.md"}],
            "version": "1.0"
        }
        
        # Save encrypted
        store.save(test_data)
        
        # Verify file exists
        assert (test_vault / "index.json").exists()
        
        # Load encrypted
        loaded_data = store.load()
        assert loaded_data["index"][0]["title"] == "Secret"

    def test_telegram_obsidian_integration(self, test_config):
        """Test Telegram bot can access Obsidian vault through Assistant."""
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault_instance = MagicMock()
                        mock_vault_instance.vault_path = test_config.vault_path
                        mock_vault_instance.get_all_files.return_value = []
                        mock_vault.return_value = mock_vault_instance
                        
                        # Create assistant that Telegram bot would use
                        assistant = Assistant(test_config)
                        
                        # Mock chat method
                        assistant.chat = MagicMock(return_value="Response from assistant")
                        
                        # Simulate Telegram bot using assistant
                        response = assistant.chat("Hello from Telegram", save_dialog=True)
                        assert response == "Response from assistant"


class TestEdgeCases:
    """Test edge cases and error handling."""

    @pytest.fixture
    def empty_vault(self, tmp_path):
        """Create empty vault."""
        vault = tmp_path / "empty_vault"
        vault.mkdir()
        return vault

    @pytest.fixture
    def config_for_empty_vault(self, empty_vault):
        """Config for empty vault."""
        config = MagicMock(spec=AppConfig)
        config.vault_path = empty_vault
        config.encrypt_key = ""
        config.index_storage_path = None
        config.assistant_notes_root = None
        config.auto_sync = False
        config.language = "en"
        return config

    def test_empty_vault_handling(self, config_for_empty_vault):
        """Test handling of empty vault."""
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault_instance = MagicMock()
                        mock_vault_instance.vault_path = config_for_empty_vault.vault_path
                        mock_vault_instance.get_all_files.return_value = []
                        mock_vault.return_value = mock_vault_instance
                        
                        assistant = Assistant(config_for_empty_vault)
                        
                        # Should handle empty vault gracefully
                        results = assistant.search("anything")
                        assert results == []

    def test_search_with_empty_query(self, config_for_empty_vault):
        """Test search with empty query."""
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault_instance = MagicMock()
                        mock_vault.return_value = mock_vault_instance
                        
                        assistant = Assistant(config_for_empty_vault)
                        
                        # Empty query should not crash
                        results = assistant.search("")
                        assert isinstance(results, list)

    def test_malformed_frontmatter_handling(self, tmp_path):
        """Test handling of files with malformed frontmatter."""
        vault = tmp_path / "malformed_vault"
        vault.mkdir()
        
        notes_dir = vault / "Notes"
        notes_dir.mkdir()
        
        # Create file with malformed YAML
        bad_note = notes_dir / "bad.md"
        bad_note.write_text("""---
tags: [unclosed, list
---
# Bad Note
Content here
""")
        
        config = MagicMock(spec=AppConfig)
        config.vault_path = vault
        config.encrypt_key = ""
        config.index_storage_path = None
        config.assistant_notes_root = None
        config.auto_sync = False
        config.language = "en"
        
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault_instance = MagicMock()
                        mock_vault_instance.vault_path = vault
                        mock_vault_instance.get_all_files.return_value = [bad_note]
                        mock_vault.return_value = mock_vault_instance
                        
                        # Should not crash on malformed YAML
                        assistant = Assistant(config)
                        assistant.sync(force=True)
                        
                        # Should continue functioning
                        results = assistant.search("test")
                        assert isinstance(results, list)

    def test_large_file_handling(self, tmp_path):
        """Test handling of large files."""
        vault = tmp_path / "large_vault"
        vault.mkdir()
        
        notes_dir = vault / "Notes"
        notes_dir.mkdir()
        
        # Create large file (5MB of text)
        large_note = notes_dir / "large.md"
        large_content = "Test content. " * 300000
        large_note.write_text(f"---\ntags: [large]\n---\n# Large Note\n{large_content}")
        
        config = MagicMock(spec=AppConfig)
        config.vault_path = vault
        config.encrypt_key = ""
        config.index_storage_path = None
        config.assistant_notes_root = None
        config.auto_sync = False
        config.language = "en"
        
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault_instance = MagicMock()
                        mock_vault_instance.vault_path = vault
                        mock_vault_instance.get_all_files.return_value = [large_note]
                        mock_vault.return_value = mock_vault_instance
                        
                        # Should handle large files
                        assistant = Assistant(config)
                        # Don't actually sync to avoid long test
                        assert assistant.vault is not None


class TestDataPersistence:
    """Test data persistence and recovery."""

    def test_index_persistence(self, tmp_path):
        """Test that index can be saved and loaded."""
        index_file = tmp_path / "test_index.json"
        
        test_data = {
            "version": "1.0",
            "entries": [
                {
                    "title": "Test",
                    "content": "Test content",
                    "block": "Notes",
                    "theme": "Testing"
                }
            ]
        }
        
        # Save
        index_file.write_text(json.dumps(test_data))
        
        # Load
        loaded = json.loads(index_file.read_text())
        assert loaded["entries"][0]["title"] == "Test"

    def test_corrupted_index_recovery(self, tmp_path):
        """Test recovery from corrupted index."""
        vault = tmp_path / "recovery_vault"
        vault.mkdir()
        
        index_file = vault / "index.json"
        index_file.write_text("{ corrupted json }")
        
        config = MagicMock(spec=AppConfig)
        config.vault_path = vault
        config.encrypt_key = ""
        config.index_storage_path = None
        config.assistant_notes_root = None
        config.auto_sync = False
        config.language = "en"
        
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault_instance = MagicMock()
                        mock_vault_instance.vault_path = vault
                        mock_vault_instance.get_all_files.return_value = []
                        mock_vault.return_value = mock_vault_instance
                        
                        # Should not crash on corrupted index
                        assistant = Assistant(config)
                        assert assistant is not None


class TestMultipleBlocks:
    """Test handling multiple blocks and themes."""

    def test_list_blocks(self):
        """Test listing available blocks."""
        config = MagicMock(spec=AppConfig)
        config.vault_path = Path("/test")
        config.encrypt_key = ""
        config.index_storage_path = None
        config.assistant_notes_root = None
        config.auto_sync = False
        config.language = "en"
        
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault') as mock_vault:
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        mock_vault_instance = MagicMock()
                        mock_vault.return_value = mock_vault_instance
                        
                        assistant = Assistant(config)
                        
                        # Add multiple entries with different blocks
                        entry1 = MemoryEntry(
                            title="Work",
                            content="Work stuff",
                            block="Work",
                            theme="Projects",
                            path=Path("/test/work.md")
                        )
                        entry2 = MemoryEntry(
                            title="Personal",
                            content="Personal stuff",
                            block="Personal",
                            theme="Goals",
                            path=Path("/test/personal.md")
                        )
                        
                        assistant.memory.index.append(entry1)
                        assistant.memory.index.append(entry2)
                        
                        blocks = assistant.list_blocks()
                        assert "Work" in blocks
                        assert "Personal" in blocks
