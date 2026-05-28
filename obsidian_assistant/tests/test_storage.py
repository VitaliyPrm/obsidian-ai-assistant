# -*- coding: utf-8 -*-
"""Tests for storage module."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from obsidian_assistant.storage import EncryptedMemoryStore


class TestEncryptedMemoryStore:
    """Tests for EncryptedMemoryStore class."""

    @pytest.fixture
    def mock_cipher(self):
        """Create mock cipher."""
        cipher = MagicMock()
        cipher.encrypt_file = MagicMock()
        cipher.decrypt_file = MagicMock()
        return cipher

    @pytest.fixture
    def temp_path(self, tmp_path):
        """Create temporary storage path."""
        return tmp_path / "storage" / "index.enc"

    def test_init_creates_parent(self, mock_cipher, temp_path):
        """Test that init creates parent directories."""
        store = EncryptedMemoryStore(temp_path, mock_cipher)
        assert temp_path.parent.exists()

    def test_save_encrites_data(self, mock_cipher, temp_path):
        """Test that save encrypts data."""
        store = EncryptedMemoryStore(temp_path, mock_cipher)
        data = {"entries": []}

        store.save(data)

        mock_cipher.encrypt_file.assert_called_once()
        args = mock_cipher.encrypt_file.call_args
        assert args[0][0] == temp_path

    def test_save_encrites_json(self, mock_cipher, temp_path):
        """Test that data is serialized to JSON before encryption."""
        store = EncryptedMemoryStore(temp_path, mock_cipher)
        data = {"entries": [{"block": "test"}]}

        store.save(data)

        # Verify encrypt_file was called with bytes
        call_args = mock_cipher.encrypt_file.call_args
        payload = call_args[0][1]
        assert isinstance(payload, bytes)

    def test_load_empty(self, mock_cipher, temp_path):
        """Test loading when file doesn't exist."""
        store = EncryptedMemoryStore(temp_path, mock_cipher)
        result = store.load()

        assert result == {}

    def test_load_returns_decrypted(self, mock_cipher, temp_path):
        """Test loading returns decrypted data."""
        # Pre-create file
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path.write_bytes(b"encrypted")

        store = EncryptedMemoryStore(temp_path, mock_cipher)
        mock_cipher.decrypt_file.return_value = b'{"key": "value"}'

        result = store.load()

        assert result == {"key": "value"}

    def test_load_parses_json(self, mock_cipher, temp_path):
        """Test that decrypted data is parsed as JSON."""
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path.write_bytes(b"encrypted")

        store = EncryptedMemoryStore(temp_path, mock_cipher)
        mock_cipher.decrypt_file.return_value = b'{"entries": [{"block": "test"}]}'

        result = store.load()

        assert "entries" in result
        assert result["entries"] == [{"block": "test"}]

    def test_save_load_roundtrip(self, mock_cipher, temp_path):
        """Test save and load roundtrip."""
        store = EncryptedMemoryStore(temp_path, mock_cipher)
        original = {"entries": [{"block": "test", "theme": "test"}]}

        store.save(original)

        # Simulate decryption
        mock_cipher.decrypt_file.return_value = (
            b'{"entries": [{"block": "test", "theme": "test"}]}'
        )
        # Create file to trigger load path
        temp_path.write_bytes(b"encrypted")
        result = store.load()

        assert result == original
