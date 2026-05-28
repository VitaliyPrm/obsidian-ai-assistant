"""Telegram бот с полной интеграцией Assistant — сохранение в Vault, поиск, чат."""

from __future__ import annotations

import logging
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

if TYPE_CHECKING:
    from obsidian_assistant.config import AppConfig
    from obsidian_assistant.assistant import Assistant

from obsidian_assistant.transcriber import transcribe_audio

logger = logging.getLogger(__name__)


def create_bot(config: AppConfig) -> TelegramAssistantBot:
    """Создаёт экземпляр бота с заданной конфигурацией."""
    token = config.telegram_token
    if not token:
        raise ValueError("TELEGRAM_TOKEN не установлен в .env файле")
    return TelegramAssistantBot(config)


class TelegramAssistantBot:
    """Telegram бот с интеграцией Assistant."""

    DEFAULT_BLOCK = "Telegram"
    DEFAULT_THEME = "Inbox"
    MAX_HISTORY = 10

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.token = config.telegram_token
        self.allowed_chat_ids = config.allowed_chat_ids
        self.application: Application | None = None
        self._assistant: Assistant | None = None
        self._history: dict[int, list[dict[str, str]]] = defaultdict(list)

        # Проверяем, что VAULT_PATH задан
        if config.vault_path is None:
            raise ValueError(
                "VAULT_PATH не задан. Создайте .env файл с VAULT_PATH=путь_к_vault"
            )
        vault_path_str = str(config.vault_path).strip()
        if not vault_path_str or vault_path_str == ".":
            raise ValueError(
                "VAULT_PATH не задан. Создайте .env файл с VAULT_PATH=путь_к_vault"
            )

        # Настраиваем логирование: консоль + файл
        logging.basicConfig(
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            level=logging.INFO,
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler("bot_log.txt", encoding="utf-8"),
            ],
        )

    @property
    def assistant(self) -> Assistant:
        """Ленивая инициализация Assistant."""
        if self._assistant is None:
            logger.info("Инициализация Assistant...")
            self._assistant = Assistant(self.config)
            logger.info(
                "Assistant готов. Записей: %d", len(self._assistant.memory.index)
            )
        return self._assistant

    def is_allowed_user(self, chat_id: int) -> bool:
        """Проверяет, разрешён ли пользователю доступ к боту."""
        if not self.allowed_chat_ids:
            return True
        return chat_id in self.allowed_chat_ids

    def _get_history(self, chat_id: int) -> list[dict[str, str]]:
        """Возвращает историю диалога для chat_id."""
        return list(self._history.get(chat_id, []))

    def _add_to_history(self, chat_id: int, role: str, content: str) -> None:
        """Добавляет сообщение в историю диалога."""
        self._history[chat_id].append({"role": role, "content": content})
        if len(self._history[chat_id]) > self.MAX_HISTORY * 2:
            self._history[chat_id] = self._history[chat_id][-self.MAX_HISTORY * 2 :]

    def _clear_history(self, chat_id: int) -> None:
        """Очищает историю диалога."""
        self._history.pop(chat_id, None)

    async def _authorize(self, update: Update) -> bool:
        """Проверяет авторизацию и отправляет сообщение при отказе."""
        if update.effective_chat is None or update.message is None:
            return False
        chat_id = update.effective_chat.id
        if not self.is_allowed_user(chat_id):
            await update.message.reply_text("⛔ Доступ запрещён.")
            return False
        return True

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработчик команды /start."""
        if not await self._authorize(update):
            return
        if update.message is None:
            return

        vault_info = (
            f"\n📁 Vault: {self.config.vault_path}" if self.config.vault_path else ""
        )
        await update.message.reply_text(
            "🤖 Привет! Я AI-ассистент с интеграцией в Obsidian.\n\n"
            "Отправь мне текст или голос — я сохраню это в Vault.\n"
            "Используй команды для поиска и работы с памятью."
            f"{vault_info}\n\n"
            "Напиши /help для списка команд."
        )

    async def help_command(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Обработчик команды /help."""
        if not await self._authorize(update):
            return
        if update.message is None:
            return

        help_text = (
            "📋 Доступные команды:\n\n"
            "/start — приветствие\n"
            "/help — это сообщение\n"
            "/search <запрос> [--block <блок>] [--theme <тема>] — поиск по памяти\n"
            "/chat <вопрос> — чат с контекстом из памяти\n"
            "/clear — очистить историю диалога\n"
            "/status — статус памяти\n"
            "/new <текст> — быстрое создание заметки\n\n"
            "💡 Просто отправь текст или голосовое сообщение — "
            "я автоматически сохраню его в Vault."
        )
        await update.message.reply_text(help_text)

    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработчик команды /status."""
        if not await self._authorize(update):
            return
        if update.message is None:
            return

        try:
            blocks = self.assistant.list_blocks()
            total_entries = len(self.assistant.memory.index)
            vault_path = self.assistant.vault.vault_path

            status_text = (
                f"📊 Статус ассистента\n\n"
                f"📁 Vault: {vault_path}\n"
                f"📝 Записей в индексе: {total_entries}\n"
                f"📦 Блоков: {len(blocks)}"
            )
            if blocks:
                status_text += "\n\n📂 Структура:\n"
                for block, themes in blocks.items():
                    themes_str = ", ".join(sorted(themes)) or "—"
                    status_text += f"  • {block}: {themes_str}\n"

            await update.message.reply_text(status_text)
        except Exception as e:
            logger.error(f"Ошибка статуса: {e}", exc_info=True)
            await update.message.reply_text(f"❌ Ошибка: {e}")

    async def search(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработчик команды /search с поддержкой фильтров."""
        if not await self._authorize(update):
            return
        if update.message is None:
            return

        args = context.args or []
        if not args:
            await update.message.reply_text(
                "🔍 Укажи запрос: /search <текст> [--block <блок>] [--theme <тема>]"
            )
            return

        # Парсим аргументы
        query_parts: list[str] = []
        block_filter: str | None = None
        theme_filter: str | None = None
        i = 0
        while i < len(args):
            if args[i] == "--block" and i + 1 < len(args):
                block_filter = args[i + 1]
                i += 2
            elif args[i] == "--theme" and i + 1 < len(args):
                theme_filter = args[i + 1]
                i += 2
            else:
                query_parts.append(args[i])
                i += 1

        query = " ".join(query_parts)
        if not query:
            await update.message.reply_text("🔍 Укажи запрос для поиска.")
            return

        from obsidian_assistant.memory import SearchFilters

        filters = SearchFilters(block=block_filter, theme=theme_filter)

        try:
            filter_info = ""
            if block_filter:
                filter_info += f" [блок: {block_filter}]"
            if theme_filter:
                filter_info += f" [тема: {theme_filter}]"

            await update.message.reply_text(f"🔍 Ищу: {query}{filter_info}...")
            results = self.assistant.search(query, top_k=5, filters=filters)

            if not results:
                await update.message.reply_text("Ничего не найдено.")
                return

            response = f"🔍 Найдено {len(results)} результатов:\n\n"
            for i, entry in enumerate(results, 1):
                preview = entry.content[:200].replace("\n", " ")
                response += (
                    f"{i}. [{entry.block}/{entry.theme}] {entry.title}\n"
                    f"   {preview}...\n\n"
                )

            await update.message.reply_text(response)
        except Exception as e:
            logger.error(f"Ошибка поиска: {e}", exc_info=True)
            await update.message.reply_text(f"❌ Ошибка поиска: {e}")

    async def chat(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработчик команды /chat."""
        if not await self._authorize(update):
            return
        if update.message is None or update.effective_chat is None:
            return

        args = context.args or []
        prompt = " ".join(args)
        if not prompt:
            await update.message.reply_text("💬 Задай вопрос: /chat <вопрос>")
            return

        # Проверяем, настроена ли локальная модель
        if self.config.model_backend == "local" and not self.config.local_model_cmd:
            await update.message.reply_text(
                "⚠️ Локальная модель не настроена.\n"
                "Задай LOCAL_MODEL_CMD в .env для работы чата."
            )
            return

        chat_id = update.effective_chat.id
        history = self._get_history(chat_id)

        try:
            await update.message.reply_text("🤔 Думаю...")
            response = self.assistant.chat(prompt, save_dialog=True, history=history)
            self._add_to_history(chat_id, "user", prompt)
            self._add_to_history(chat_id, "assistant", response)
            await update.message.reply_text(f"🤖 {response}")
        except Exception as e:
            logger.error(f"Ошибка чата: {e}", exc_info=True)
            await update.message.reply_text(f"❌ Ошибка: {e}")

    async def clear_history(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Обработчик команды /clear — очищает историю диалога."""
        if not await self._authorize(update):
            return
        if update.message is None or update.effective_chat is None:
            return

        chat_id = update.effective_chat.id
        self._clear_history(chat_id)
        await update.message.reply_text("🗑️ История диалога очищена.")

    async def create_note(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Обработчик команды /new."""
        if not await self._authorize(update):
            return
        if update.message is None:
            return

        args = context.args or []
        text = " ".join(args)
        if not text:
            await update.message.reply_text("📝 Укажи текст заметки: /new <текст>")
            return

        try:
            note_path = self.assistant.add_memory(
                block=self.DEFAULT_BLOCK,
                theme=self.DEFAULT_THEME,
                title=text[:50],
                content=text,
            )
            await update.message.reply_text(f"✅ Заметка сохранена:\n{note_path}")
        except Exception as e:
            logger.error(f"Ошибка сохранения: {e}", exc_info=True)
            await update.message.reply_text(f"❌ Ошибка: {e}")

    async def handle_text(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Обработчик текстовых сообщений — сохраняет в Vault."""
        if not await self._authorize(update):
            return
        if update.message is None:
            return

        text = update.message.text
        if not text:
            return

        try:
            note_path = self.assistant.add_memory(
                block=self.DEFAULT_BLOCK,
                theme=self.DEFAULT_THEME,
                title=text[:50],
                content=text,
            )
            await update.message.reply_text(f"📝 Сохранено в Vault:\n{note_path.name}")
        except Exception as e:
            logger.error(f"Ошибка сохранения текста: {e}", exc_info=True)
            await update.message.reply_text(f"❌ Ошибка сохранения: {e}")

    async def handle_voice(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Обработчик голосовых сообщений — транскрибирует и сохраняет."""
        if not await self._authorize(update):
            return
        if update.message is None:
            return

        voice = update.message.voice
        if not voice:
            return

        await update.message.reply_text(
            "🎤 Получено голосовое сообщение. Транскрибирую..."
        )

        try:
            file = await context.bot.get_file(voice.file_id)

            with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
                tmp_path = Path(tmp.name)
                await file.download_to_drive(tmp_path)

            logger.info(f"Скачано голосовое сообщение: {tmp_path}")

            # Транскрибируем с учётом языка из конфига
            text = transcribe_audio(
                tmp_path,
                model_size=self.config.whisper_model,
                language=self.config.language,
            )

            tmp_path.unlink()

            if not text.strip():
                await update.message.reply_text("⚠️ Не удалось распознать речь.")
                return

            # Сохраняем транскрипцию в Vault
            note_path = self.assistant.add_memory(
                block=self.DEFAULT_BLOCK,
                theme="Voice",
                title=f"Voice {update.message.date.isoformat()}",
                content=text,
            )

            await update.message.reply_text(
                f"📝 Транскрибация:\n\n{text}\n\n" f"💾 Сохранено: {note_path.name}"
            )

        except Exception as e:
            logger.error(f"Ошибка при транскрибации: {e}", exc_info=True)
            await update.message.reply_text(f"❌ Ошибка: {e}")

    def run(self) -> None:
        """Запускает бота."""
        logger.info(f"Запуск бота с токеном: {self.token[:10]}...")

        self.application = Application.builder().token(self.token).build()

        # Команды
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status))
        self.application.add_handler(CommandHandler("search", self.search))
        self.application.add_handler(CommandHandler("chat", self.chat))
        self.application.add_handler(CommandHandler("clear", self.clear_history))
        self.application.add_handler(CommandHandler("new", self.create_note))

        # Сообщения
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text)
        )
        self.application.add_handler(MessageHandler(filters.VOICE, self.handle_voice))

        logger.info("Бот запущен. Ожидание сообщений...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)
