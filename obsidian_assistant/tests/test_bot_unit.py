# -*- coding: utf-8 -*-
"""Unit tests for Telegram bot."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from obsidian_assistant.config import AppConfig
from obsidian_assistant.telegram_bot import create_bot, TelegramAssistantBot


class TestTelegramAssistantBot:
    """Tests for TelegramAssistantBot class."""

    @pytest.fixture
    def mock_config(self):
        """Create mock config."""
        config = MagicMock(spec=AppConfig)
        config.telegram_token = "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
        config.allowed_chat_ids = [123456789]
        config.vault_path = Path("/test/vault")
        config.whisper_model = "small"
        config.language = "multilingual"
        config.model_backend = "local"
        config.local_model_cmd = ""
        return config

    def _create_update(self, chat_id=123456789):
        """Create mock update with async reply_text."""
        update = MagicMock()
        update.effective_chat = MagicMock()
        update.effective_chat.id = chat_id
        update.message = MagicMock()
        update.message.reply_text = AsyncMock()
        return update

    def _create_context(self, args=None):
        """Create mock context."""
        context = MagicMock()
        context.args = args or []
        return context

    def test_bot_creation_success(self, mock_config):
        """Test bot can be created with valid config."""
        bot = TelegramAssistantBot(mock_config)
        assert bot.config == mock_config
        assert bot.token == mock_config.telegram_token
        assert bot.allowed_chat_ids == mock_config.allowed_chat_ids

    def test_bot_creation_no_token(self):
        """Test bot creation fails without token."""
        config = MagicMock(spec=AppConfig)
        config.telegram_token = ""
        with pytest.raises(ValueError, match="TELEGRAM_TOKEN"):
            create_bot(config)

    def test_bot_creation_no_vault_path(self, mock_config):
        """Test bot creation fails without vault path."""
        mock_config.vault_path = Path("")
        with pytest.raises(ValueError, match="VAULT_PATH"):
            TelegramAssistantBot(mock_config)

    def test_is_allowed_user_with_empty_list(self, mock_config):
        """Test allows all when allowed_chat_ids is empty."""
        mock_config.allowed_chat_ids = []
        bot = TelegramAssistantBot(mock_config)
        assert bot.is_allowed_user(999999999) is True

    def test_is_allowed_user_with_allowed_id(self, mock_config):
        """Test allows allowed chat ID."""
        bot = TelegramAssistantBot(mock_config)
        assert bot.is_allowed_user(123456789) is True

    def test_is_allowed_user_with_disallowed_id(self, mock_config):
        """Test rejects disallowed chat ID."""
        bot = TelegramAssistantBot(mock_config)
        assert bot.is_allowed_user(999999999) is False

    @pytest.mark.asyncio
    async def test_authorize_success(self, mock_config):
        """Test successful authorization."""
        bot = TelegramAssistantBot(mock_config)
        update = self._create_update(123456789)

        result = await bot._authorize(update)
        assert result is True

    @pytest.mark.asyncio
    async def test_authorize_rejected(self, mock_config):
        """Test rejected authorization."""
        bot = TelegramAssistantBot(mock_config)
        update = self._create_update(999999999)

        result = await bot._authorize(update)
        assert result is False
        update.message.reply_text.assert_awaited_once_with("⛔ Доступ запрещён.")

    @pytest.mark.asyncio
    async def test_authorize_no_chat(self, mock_config):
        """Test authorization fails when chat is None."""
        bot = TelegramAssistantBot(mock_config)

        update = MagicMock()
        update.effective_chat = None
        update.message = None

        result = await bot._authorize(update)
        assert result is False

    @pytest.mark.asyncio
    async def test_start_command(self, mock_config):
        """Test /start command handler."""
        bot = TelegramAssistantBot(mock_config)
        update = self._create_update()

        await bot.start(update, MagicMock())

        update.message.reply_text.assert_awaited_once()
        call_args = update.message.reply_text.await_args[0][0]
        assert "AI-ассистент" in call_args
        assert "Obsidian" in call_args

    @pytest.mark.asyncio
    async def test_help_command(self, mock_config):
        """Test /help command handler."""
        bot = TelegramAssistantBot(mock_config)
        update = self._create_update()

        await bot.help_command(update, MagicMock())

        update.message.reply_text.assert_awaited_once()
        call_args = update.message.reply_text.await_args[0][0]
        assert "/search" in call_args
        assert "/chat" in call_args

    @pytest.mark.asyncio
    async def test_search_empty_query(self, mock_config):
        """Test /search with empty query."""
        bot = TelegramAssistantBot(mock_config)
        update = self._create_update()
        context = self._create_context([])

        await bot.search(update, context)

        update.message.reply_text.assert_awaited_once_with(
            "🔍 Укажи запрос: /search <текст> [--block <блок>] [--theme <тема>]"
        )

    @pytest.mark.asyncio
    async def test_chat_empty_prompt(self, mock_config):
        """Test /chat with empty prompt."""
        bot = TelegramAssistantBot(mock_config)
        update = self._create_update()
        context = self._create_context([])

        await bot.chat(update, context)

        update.message.reply_text.assert_awaited_once_with(
            "💬 Задай вопрос: /chat <вопрос>"
        )

    @pytest.mark.asyncio
    async def test_new_note_command(self, mock_config):
        """Test /new command handler."""
        bot = TelegramAssistantBot(mock_config)
        bot._assistant = MagicMock()
        bot._assistant.add_memory.return_value = Path("/test/vault/AI-Memory/test.md")

        update = self._create_update()
        context = self._create_context(["Тестовая заметка"])

        await bot.create_note(update, context)

        update.message.reply_text.assert_awaited_once()
        call_args = update.message.reply_text.await_args[0][0]
        assert "Заметка сохранена" in call_args

    @pytest.mark.asyncio
    async def test_handle_text_message(self, mock_config):
        """Test handling text message."""
        bot = TelegramAssistantBot(mock_config)
        bot._assistant = MagicMock()
        bot._assistant.add_memory.return_value = Path("/test/vault/AI-Memory/test.md")

        update = self._create_update()
        update.message.text = "Тестовое сообщение"

        await bot.handle_text(update, MagicMock())

        update.message.reply_text.assert_awaited_once()
        call_args = update.message.reply_text.await_args[0][0]
        assert "Сохранено в Vault" in call_args

    @pytest.mark.asyncio
    async def test_handle_voice_message(self, mock_config):
        """Test handling voice message."""
        bot = TelegramAssistantBot(mock_config)
        bot._assistant = MagicMock()
        bot._assistant.add_memory.return_value = Path("/test/vault/AI-Memory/voice.md")

        update = self._create_update()
        update.message.voice = MagicMock()
        update.message.voice.file_id = "AgACAxIAAxkDAAIB"
        update.message.date.isoformat.return_value = "2024-01-01T12:00:00"

        context = MagicMock()
        context.bot.get_file = AsyncMock()
        context.bot.get_file.return_value.download_to_drive = AsyncMock()

        # Mock transcribe_audio
        with patch(
            "obsidian_assistant.telegram_bot.transcribe_audio",
            return_value="Распознанный текст",
        ):
            await bot.handle_voice(update, context)

        update.message.reply_text.assert_awaited()
