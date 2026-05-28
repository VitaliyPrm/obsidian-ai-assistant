# -*- coding: utf-8 -*-
"""Tests for transcription module."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from obsidian_assistant.config import AppConfig
from obsidian_assistant.transcriber import transcribe_audio


class TestAppConfig:
    """Tests for AppConfig."""

    def test_from_env_reads_variables(self, monkeypatch):
        """Test reading environment variables."""
        monkeypatch.setenv("VAULT_PATH", "/test/vault")
        monkeypatch.setenv("WHISPER_MODEL", "base")
        monkeypatch.setenv("TRANSCRIBER_BACKEND", "whisper_local")

        config = AppConfig.from_env()

        assert config.vault_path == Path("/test/vault")
        assert config.whisper_model == "base"
        assert config.transcriber_backend == "whisper_local"

    def test_from_env_uses_defaults(self, monkeypatch):
        """Test using default values."""
        monkeypatch.delenv("VAULT_PATH", raising=False)
        monkeypatch.delenv("WHISPER_MODEL", raising=False)
        monkeypatch.delenv("TRANSCRIBER_BACKEND", raising=False)

        config = AppConfig.from_env()

        assert config.vault_path == Path("")
        assert config.whisper_model == "small"
        assert config.transcriber_backend == "whisper_local"


class TestTranscribeAudio:
    """Tests for transcribe_audio function."""

    @patch("faster_whisper.WhisperModel")
    def test_transcribe_returns_text(self, mock_model_class):
        """Test successful transcription."""
        mock_model = MagicMock()
        mock_model.transcribe.return_value = (
            [
                MagicMock(text="Hello, world!"),
                MagicMock(text=" This is a test."),
            ],
            None,
        )
        mock_model_class.return_value = mock_model

        result = transcribe_audio(Path("test.ogg"), model_size="tiny")

        assert result == "Hello, world! This is a test."
        mock_model.transcribe.assert_called_once_with("test.ogg")

    @patch("faster_whisper.WhisperModel")
    def test_transcribe_with_language(self, mock_model_class):
        """Test that language parameter is passed to WhisperModel.transcribe."""
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([MagicMock(text="Привет")], None)
        mock_model_class.return_value = mock_model

        result = transcribe_audio(Path("test.ogg"), model_size="tiny", language="ru")

        assert result == "Привет"
        mock_model.transcribe.assert_called_once_with("test.ogg", language="ru")

    @patch("faster_whisper.WhisperModel")
    def test_transcribe_multilingual_no_language(self, mock_model_class):
        """Test that multilingual mode does not pass language to transcribe."""
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([MagicMock(text="Hello")], None)
        mock_model_class.return_value = mock_model

        result = transcribe_audio(
            Path("test.ogg"), model_size="tiny", language="multilingual"
        )

        assert result == "Hello"
        mock_model.transcribe.assert_called_once_with("test.ogg")

    @patch("faster_whisper.WhisperModel")
    def test_transcribe_with_different_models(self, mock_model_class):
        """Test with different model sizes."""
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([MagicMock(text="text")], None)
        mock_model_class.return_value = mock_model

        for model_size in ["tiny", "base", "small", "medium"]:
            transcribe_audio(Path("test.ogg"), model_size=model_size)
            mock_model_class.assert_called_with(
                model_size, device="cpu", compute_type="int8"
            )

    def test_transcribe_raises_error_when_not_installed(self):
        """Test error when dependency is missing."""
        with patch.dict("sys.modules", {"faster_whisper": None}):
            with pytest.raises(ImportError, match="faster-whisper"):
                transcribe_audio(Path("test.ogg"))


class TestUtils:
    """Tests for utils."""

    def test_slugify_cyrillic(self):
        """Test slugify with Cyrillic text."""
        from obsidian_assistant.utils import slugify

        assert slugify("Привет, мир!") == "privet-mir"
        assert slugify("Тестовый блок темы") == "testovyj-blok-temy"

    def test_slugify_latin(self):
        """Test slugify with Latin text."""
        from obsidian_assistant.utils import slugify

        assert slugify("Hello World") == "hello-world"
        assert slugify("Test-Block_123") == "test-block_123"


class TestTelegramBotImport:
    """Tests for Telegram bot import."""

    def test_can_import_telegram_bot(self):
        """Test that bot can be imported."""
        from obsidian_assistant.telegram_bot import create_bot, TelegramAssistantBot

        assert create_bot is not None
        assert TelegramAssistantBot is not None

    def test_can_import_cli(self):
        """Test that CLI can be imported."""
        from obsidian_assistant.cli import app

        assert app is not None
