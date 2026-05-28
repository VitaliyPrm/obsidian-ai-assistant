# -*- coding: utf-8 -*-
"""Tests for assistant module."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from obsidian_assistant.assistant import Assistant
from obsidian_assistant.memory import MemoryEntry


class TestAssistant:
    """Tests for Assistant class."""

    @pytest.fixture
    def mock_config(self, tmp_path):
        """Create mock config."""
        config = MagicMock()
        config.vault_path = tmp_path
        config.assistant_notes_root = None
        config.encrypt_key = ""
        config.index_storage_path = None
        config.auto_sync = False
        config.language = "multilingual"
        return config

    @pytest.fixture
    def assistant(self, mock_config):
        """Create Assistant instance."""
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault'):
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        return Assistant(mock_config)

    def test_init(self, mock_config):
        """Test initialization."""
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault'):
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        assistant = Assistant(mock_config)
                        
        assert assistant.config == mock_config
        assert assistant.store is None

    def test_init_with_encryption(self, mock_config, tmp_path):
        """Test initialization with encryption."""
        mock_config.encrypt_key = "test_key"
        mock_config.index_storage_path = tmp_path / "index.enc"
        
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault'):
                    with patch('obsidian_assistant.assistant.FileCipher'):
                        with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                            assistant = Assistant(mock_config)
                            
        assert assistant.store is not None

    def test_init_auto_sync(self, mock_config):
        """Test that auto_sync triggers sync on init."""
        mock_config.auto_sync = True
        
        with patch('obsidian_assistant.assistant.get_embeddings_adapter'):
            with patch('obsidian_assistant.assistant.get_text_model_adapter'):
                with patch('obsidian_assistant.assistant.ObsidianVault'):
                    with patch('obsidian_assistant.assistant.EncryptedMemoryStore'):
                        with patch.object(Assistant, 'sync') as mock_sync:
                            Assistant(mock_config)
                            mock_sync.assert_called_once_with(force=False)

    def test_sync(self, assistant):
        """Test sync method."""
        with patch.object(assistant.memory, 'sync') as mock_sync:
            assistant.sync(force=False)
            mock_sync.assert_called_once()

    def test_add_memory(self, assistant):
        """Test adding memory."""
        mock_path = Path("/test/vault/note.md")
        with patch.object(assistant.memory, 'add_memory', return_value=mock_path):
            with patch.object(assistant, 'sync'):
                result = assistant.add_memory("block", "theme", "title", "content")
                
        assert result == mock_path

    def test_search(self, assistant):
        """Test search method."""
        mock_entry = MemoryEntry("block", "theme", "title", Path("test.md"), "content")
        
        with patch.object(assistant.memory, 'search', return_value=[mock_entry]):
            results = assistant.search("query", top_k=5)
            
        assert len(results) == 1
        assert results[0] == mock_entry

    def test_list_blocks(self, assistant):
        """Test listing blocks."""
        mock_blocks = {"Работа": {"Идеи", "Планы"}}
        
        with patch.object(assistant.memory, 'list_blocks', return_value=mock_blocks):
            result = assistant.list_blocks()
            
        assert result == mock_blocks

    def test_chat(self, assistant):
        """Test chat method."""
        mock_response = "AI response"
        
        with patch.object(assistant, 'sync'):
            with patch.object(assistant, 'search', return_value=[]):
                with patch.object(assistant.text_model, 'generate', return_value=mock_response):
                    with patch.object(assistant, 'add_memory'):
                        result = assistant.chat("question", save_dialog=True)
                        
        assert result == mock_response

    def test_chat_without_saving(self, assistant):
        """Test chat without saving dialog."""
        mock_response = "AI response"
        
        with patch.object(assistant, 'sync'):
            with patch.object(assistant, 'search', return_value=[]):
                with patch.object(assistant.text_model, 'generate', return_value=mock_response):
                    with patch.object(assistant, 'add_memory') as mock_add:
                        result = assistant.chat("question", save_dialog=False)
                        
                        mock_add.assert_not_called()

    def test_build_chat_prompt_no_context(self, assistant):
        """Test building chat prompt without context."""
        prompt = "Test question"
        result = assistant._build_chat_prompt(prompt, [])
        
        assert "You are an autonomous assistant" in result
        assert "Test question" in result

    def test_build_chat_prompt_with_context(self, assistant):
        """Test building chat prompt with context."""
        prompt = "Test question"
        context = [
            MemoryEntry("block", "theme", "title", Path("test.md"), "context content"),
        ]
        
        result = assistant._build_chat_prompt(prompt, context)
        
        assert "Relevant memory entries:" in result
        assert "context content" in result
        assert "Test question" in result
