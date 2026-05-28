# -*- coding: utf-8 -*-
"""Tests for Telegram bot module."""

import asyncio
import logging
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from telegram import Chat, Message, Update, User, Voice
from telegram.ext import ContextTypes

from obsidian_assistant.config import AppConfig
from obsidian_assistant.telegram_bot import TelegramAssistantBot, create_bot


class TestCreateBot:
    """Tests for create_bot factory function."""

    def test_create_bot_success(self):
        """Test bot creation with valid config."""
        mock_config = MagicMock(spec=AppConfig)
        mock_config.telegram_token = "valid_token_123"
        mock_config.vault_path = Path("/test/vault")
        mock_config.allowed_chat_ids = []

        with patch.object(TelegramAssistantBot, "__init__", return_value=None):
            bot = create_bot(mock_config)
            assert bot is not None

    def test_create_bot_no_token(self):
        """Test bot creation fails when token is missing."""
        mock_config = MagicMock(spec=AppConfig)
        mock_config.telegram_token = None
        mock_config.vault_path = Path("/test/vault")

        with pytest.raises(ValueError, match="TELEGRAM_TOKEN"):
            create_bot(mock_config)


class TestTelegramAssistantBot:
    """Tests for TelegramAssistantBot class."""

    @pytest.fixture
    def mock_config(self, tmp_path):
        """Create mock config."""
        config = MagicMock(spec=AppConfig)
        config.telegram_token = "test_token_123"
        config.vault_path = tmp_path
        config.allowed_chat_ids = [123, 456]
        config.model_backend = "openai"
        config.local_model_cmd = None
        config.whisper_model = "base"
        config.language = "en"
        return config

    @pytest.fixture
    def bot(self, mock_config):
        """Create bot instance with mocked dependencies."""
        with patch("obsidian_assistant.telegram_bot.logging.basicConfig"):
            bot = TelegramAssistantBot(mock_config)
        return bot

    def test_init_success(self, mock_config):
        """Test bot initialization."""
        with patch("obsidian_assistant.telegram_bot.logging.basicConfig"):
            bot = TelegramAssistantBot(mock_config)

        assert bot.config == mock_config
        assert bot.token == "test_token_123"
        assert bot.allowed_chat_ids == [123, 456]
        assert bot.application is None

    def test_init_no_vault(self, mock_config):
        """Test initialization fails when vault path is missing."""
        mock_config.vault_path = None

        with pytest.raises(ValueError, match="VAULT_PATH"):
            TelegramAssistantBot(mock_config)

    def test_is_allowed_user_with_whitelist(self, bot):
        """Test authorization with whitelist."""
        assert bot.is_allowed_user(123) is True
        assert bot.is_allowed_user(456) is True
        assert bot.is_allowed_user(999) is False

    def test_is_allowed_user_no_whitelist(self):
        """Test authorization without whitelist allows all."""
        mock_config = MagicMock(spec=AppConfig)
        mock_config.telegram_token = "test_token"
        mock_config.vault_path = Path("/test/vault")
        mock_config.allowed_chat_ids = []
        
        with patch("obsidian_assistant.telegram_bot.logging.basicConfig"):
            bot = TelegramAssistantBot(mock_config)
        
        assert bot.is_allowed_user(999) is True

    @pytest.mark.asyncio
    async def test_authorize_allowed_user(self, bot):
        """Test authorize allows whitelisted user."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)

        result = await bot._authorize(update)
        assert result is True

    @pytest.mark.asyncio
    async def test_authorize_blocked_user(self, bot):
        """Test authorize blocks non-whitelisted user."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 999
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()

        result = await bot._authorize(update)
        assert result is False
        update.message.reply_text.assert_called_once()

    @pytest.mark.asyncio
    async def test_authorize_no_chat(self, bot):
        """Test authorize fails with no chat."""
        update = MagicMock(spec=Update)
        update.effective_chat = None
        update.message = None

        result = await bot._authorize(update)
        assert result is False

    @pytest.mark.asyncio
    async def test_start_command_success(self, bot):
        """Test /start command."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        await bot.start(update, context)
        update.message.reply_text.assert_called_once()
        call_args = update.message.reply_text.call_args[0][0]
        assert "привет" in call_args.lower()
        assert "AI" in call_args

    @pytest.mark.asyncio
    async def test_start_command_unauthorized(self, bot):
        """Test /start command with unauthorized user."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 999
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        await bot.start(update, context)
        # Should be rejected before calling start logic
        call_args = update.message.reply_text.call_args[0][0]
        assert "доступ" in call_args.lower()

    @pytest.mark.asyncio
    async def test_help_command(self, bot):
        """Test /help command."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        await bot.help_command(update, context)
        update.message.reply_text.assert_called_once()
        call_args = update.message.reply_text.call_args[0][0]
        assert "/search" in call_args
        assert "/chat" in call_args
        assert "/new" in call_args

    @pytest.mark.asyncio
    async def test_status_command_success(self, bot):
        """Test /status command."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        bot._assistant = MagicMock()
        bot._assistant.list_blocks.return_value = {"Notes": {"Tech", "Python"}}
        bot._assistant.memory.index = ["entry1", "entry2"]
        bot._assistant.vault.vault_path = "/test/vault"

        await bot.status(update, context)
        update.message.reply_text.assert_called_once()
        call_args = update.message.reply_text.call_args[0][0]
        assert "📊" in call_args
        assert "/test/vault" in call_args

    @pytest.mark.asyncio
    async def test_status_command_error(self, bot):
        """Test /status command handles exceptions."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        bot._assistant = MagicMock()
        bot._assistant.list_blocks.side_effect = RuntimeError("Test error")

        with patch("obsidian_assistant.telegram_bot.logger") as mock_logger:
            await bot.status(update, context)
            mock_logger.error.assert_called()
        update.message.reply_text.assert_called_once()
        call_args = update.message.reply_text.call_args[0][0]
        assert "❌" in call_args

    @pytest.mark.asyncio
    async def test_search_command_no_query(self, bot):
        """Test /search command without query."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = []

        await bot.search(update, context)
        call_args = update.message.reply_text.call_args[0][0]
        assert "укажи запрос" in call_args.lower()

    @pytest.mark.asyncio
    async def test_search_command_with_query(self, bot):
        """Test /search command with query."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = ["python", "tutorial"]

        mock_entry = MagicMock()
        mock_entry.block = "Notes"
        mock_entry.theme = "Python"
        mock_entry.title = "Python Basics"
        mock_entry.content = "This is a long content " * 20

        bot._assistant = MagicMock()
        bot._assistant.search.return_value = [mock_entry]

        await bot.search(update, context)
        assert update.message.reply_text.call_count == 2  # "Ищу" + results

    @pytest.mark.asyncio
    async def test_search_command_empty_results(self, bot):
        """Test /search command with no results."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = ["nonexistent"]

        bot._assistant = MagicMock()
        bot._assistant.search.return_value = []

        await bot.search(update, context)
        assert update.message.reply_text.call_count == 2
        last_call = update.message.reply_text.call_args_list[-1][0][0]
        assert "не найдено" in last_call.lower()

    @pytest.mark.asyncio
    async def test_chat_command_no_question(self, bot):
        """Test /chat command without question."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = []

        await bot.chat(update, context)
        call_args = update.message.reply_text.call_args[0][0]
        assert "задай вопрос" in call_args.lower()

    @pytest.mark.asyncio
    async def test_chat_command_local_model_not_configured(self, bot):
        """Test /chat command fails when local model is not configured."""
        bot.config.model_backend = "local"
        bot.config.local_model_cmd = None

        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = ["what", "is", "python"]

        await bot.chat(update, context)
        call_args = update.message.reply_text.call_args[0][0]
        assert "локальная модель" in call_args.lower()

    @pytest.mark.asyncio
    async def test_chat_command_success(self, bot):
        """Test /chat command with OpenAI."""
        bot.config.model_backend = "openai"

        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = ["what", "is", "python"]

        bot._assistant = MagicMock()
        bot._assistant.chat.return_value = "Python is a programming language."

        await bot.chat(update, context)
        assert update.message.reply_text.call_count == 2  # "Думаю" + response
        last_call = update.message.reply_text.call_args_list[-1][0][0]
        assert "Python" in last_call

    @pytest.mark.asyncio
    async def test_new_command_no_text(self, bot):
        """Test /new command without text."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = []

        await bot.create_note(update, context)
        call_args = update.message.reply_text.call_args[0][0]
        assert "укажи текст" in call_args.lower()

    @pytest.mark.asyncio
    async def test_new_command_success(self, bot):
        """Test /new command creates note."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = ["my", "test", "note"]

        note_path = Path("/test/vault/note.md")
        bot._assistant = MagicMock()
        bot._assistant.add_memory.return_value = note_path

        await bot.create_note(update, context)
        bot._assistant.add_memory.assert_called_once()
        update.message.reply_text.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_text_message(self, bot):
        """Test handling text message."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.text = "Sample text message"
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        note_path = Path("/test/vault/note.md")
        bot._assistant = MagicMock()
        bot._assistant.add_memory.return_value = note_path

        await bot.handle_text(update, context)
        bot._assistant.add_memory.assert_called_once()
        assert "Telegram" in str(bot._assistant.add_memory.call_args)

    @pytest.mark.asyncio
    async def test_handle_text_unauthorized(self, bot):
        """Test handling text from unauthorized user."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 999
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        await bot.handle_text(update, context)
        # Should not process
        call_args = update.message.reply_text.call_args[0][0]
        assert "доступ" in call_args.lower()

    @pytest.mark.asyncio
    async def test_handle_voice_message(self, bot):
        """Test handling voice message."""
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            update = MagicMock(spec=Update)
            update.effective_chat = MagicMock(spec=Chat)
            update.effective_chat.id = 123
            update.message = MagicMock(spec=Message)
            update.message.date = MagicMock()
            update.message.date.isoformat.return_value = "2024-01-01T12:00:00"
            update.message.voice = MagicMock(spec=Voice)
            update.message.voice.file_id = "test_file_id"
            update.message.reply_text = AsyncMock()
            context = MagicMock()
            context.bot = MagicMock()

            mock_file = MagicMock()
            mock_file.download_to_drive = AsyncMock()
            context.bot.get_file = AsyncMock(return_value=mock_file)

            note_path = Path("/test/vault/voice.md")
            bot._assistant = MagicMock()
            bot._assistant.add_memory.return_value = note_path

            with patch("obsidian_assistant.telegram_bot.transcribe_audio") as mock_transcribe:
                mock_transcribe.return_value = "Transcribed text"
                with patch("pathlib.Path.unlink"):
                    await bot.handle_voice(update, context)

            # Should transcribe and save
            mock_transcribe.assert_called_once()
            bot._assistant.add_memory.assert_called_once()
            assert "Voice" in str(bot._assistant.add_memory.call_args)

        finally:
            Path(tmp_path).unlink(missing_ok=True)

    @pytest.mark.asyncio
    async def test_handle_voice_empty_transcription(self, bot):
        """Test voice handling with empty transcription."""
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            update = MagicMock(spec=Update)
            update.effective_chat = MagicMock(spec=Chat)
            update.effective_chat.id = 123
            update.message = MagicMock(spec=Message)
            update.message.voice = MagicMock(spec=Voice)
            update.message.reply_text = AsyncMock()
            context = MagicMock()
            context.bot = MagicMock()

            mock_file = MagicMock()
            mock_file.download_to_drive = AsyncMock()
            context.bot.get_file = AsyncMock(return_value=mock_file)

            with patch("obsidian_assistant.telegram_bot.transcribe_audio") as mock_transcribe:
                mock_transcribe.return_value = "   \n  "  # Empty after strip
                with patch("pathlib.Path.unlink"):
                    await bot.handle_voice(update, context)

            # Should warn about empty transcription
            calls = update.message.reply_text.call_args_list
            last_call = calls[-1][0][0]
            assert "не удалось распознать" in last_call.lower()

        finally:
            Path(tmp_path).unlink(missing_ok=True)

    @pytest.mark.asyncio
    async def test_chat_error_handling(self, bot):
        """Test chat error handling."""
        update = MagicMock(spec=Update)
        update.effective_chat = MagicMock(spec=Chat)
        update.effective_chat.id = 123
        update.message = MagicMock(spec=Message)
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = ["test"]

        bot._assistant = MagicMock()
        bot._assistant.chat.side_effect = RuntimeError("API Error")

        with patch("obsidian_assistant.telegram_bot.logger") as mock_logger:
            await bot.chat(update, context)
            mock_logger.error.assert_called()

        # Should show error to user
        last_call = update.message.reply_text.call_args_list[-1][0][0]
        assert "❌" in last_call



