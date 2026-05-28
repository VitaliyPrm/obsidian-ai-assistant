# -*- coding: utf-8 -*-
"""Tests for crypto module."""

import base64
import hashlib
from pathlib import Path

import pytest

from obsidian_assistant.crypto import FileCipher, derive_key


class TestDeriveKey:
    """Tests for derive_key function."""

    def test_derive_key_returns_bytes(self):
        """Test that derive_key returns bytes."""
        result = derive_key("test_secret")
        assert isinstance(result, bytes)

    def test_derive_key_deterministic(self):
        """Test that derive_key is deterministic."""
        key1 = derive_key("same_secret")
        key2 = derive_key("same_secret")
        assert key1 == key2

    def test_derive_key_unique_per_input(self):
        """Test that different inputs produce different keys."""
        key1 = derive_key("secret1")
        key2 = derive_key("secret2")
        assert key1 != key2

    def test_derive_key_format(self):
        """Test that derived key is valid base64."""
        key = derive_key("test")
        # Should be valid base64
        base64.urlsafe_b64decode(key)


class TestFileCipher:
    """Tests for FileCipher class."""

    @pytest.fixture
    def cipher(self):
        """Create FileCipher instance."""
        return FileCipher("test_secret_key")

    def test_init(self):
        """Test FileCipher initialization."""
        cipher = FileCipher("test_key")
        assert cipher.key is not None
        assert cipher.fernet is not None

    def test_encrypt_decrypt_bytes(self, cipher):
        """Test encrypt and decrypt bytes."""
        original = b"Hello, World!"
        encrypted = cipher.encrypt(original)
        decrypted = cipher.decrypt(encrypted)
        assert decrypted == original

    def test_encrypt_decrypt_different_content(self, cipher):
        """Test encrypt/decrypt with different content."""
        content = b"Sensitive data 123"
        encrypted = cipher.encrypt(content)
        assert encrypted != content  # Encrypted is different
        
        decrypted = cipher.decrypt(encrypted)
        assert decrypted == content

    def test_wrong_key_fails(self):
        """Test that wrong key fails decryption."""
        cipher1 = FileCipher("secret1")
        cipher2 = FileCipher("secret2")
        
        original = b"Secret data"
        encrypted = cipher1.encrypt(original)
        
        with pytest.raises(Exception):  # Fernet raises InvalidSignature
            cipher2.decrypt(encrypted)

    def test_encrypt_file_creates_parent(self, tmp_path, cipher):
        """Test that encrypt_file creates parent directories."""
        data = b"Test data"
        path = tmp_path / "subdir" / "encrypted.dat"
        
        cipher.encrypt_file(path, data)
        assert path.exists()

    def test_encrypt_file_encrypted_content(self, tmp_path, cipher):
        """Test that encrypted file contains encrypted data."""
        data = b"Secret information"
        path = tmp_path / "test.enc"
        
        cipher.encrypt_file(path, data)
        raw = path.read_bytes()
        
        assert raw != data  # Content is encrypted

    def test_roundtrip_encrypt_decrypt_file(self, tmp_path, cipher):
        """Test encrypting and decrypting file."""
        data = b"File content to encrypt"
        path = tmp_path / "test.enc"
        
        cipher.encrypt_file(path, data)
        decrypted = cipher.decrypt_file(path)
        
        assert decrypted == data

    def test_decrypt_nonexistent_file(self, tmp_path, cipher):
        """Test that decrypting nonexistent file raises error."""
        path = tmp_path / "nonexistent.enc"
        with pytest.raises(FileNotFoundError):
            cipher.decrypt_file(path)

    def test_derived_key_length(self):
        """Test that derived key has correct length for Fernet."""
        key = derive_key("test")
        # Fernet requires 32 bytes base64-encoded = 44 characters
        assert len(key) == 44
