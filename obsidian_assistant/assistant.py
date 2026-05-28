from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable

from .config import AppConfig
from .crypto import FileCipher
from .models import get_embeddings_adapter, get_text_model_adapter
from .obsidian import ObsidianVault
from .memory import MemoryEntry, MemoryManager, SearchFilters
from .storage import EncryptedMemoryStore

logger = logging.getLogger(__name__)


class Assistant:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.vault = ObsidianVault(
            config.vault_path,
            memory_root=config.assistant_notes_root,
        )
        self.embeddings = get_embeddings_adapter(config)
        self.text_model = get_text_model_adapter(config)
        self.store = None
        if config.encrypt_key and config.index_storage_path:
            cipher = FileCipher(config.encrypt_key)
            self.store = EncryptedMemoryStore(config.index_storage_path, cipher)

        self.memory = MemoryManager(
            vault=self.vault,
            config=config,
            embeddings=self.embeddings,
            store=self.store,
        )

        if config.auto_sync:
            logger.info("Auto-sync enabled: building memory index on startup")
            self.sync(force=False)

    def sync(self, force: bool = False) -> None:
        logger.debug(
            "Starting sync: force=%s, current_index_size=%d",
            force,
            len(self.memory.index),
        )
        if force or not self.memory.index:
            try:
                self.memory.sync()
                logger.info("Memory sync complete. Entries: %d", len(self.memory.index))
            except Exception as e:
                logger.error("Failed to sync memory: %s", e, exc_info=True)
                raise

    def add_memory(self, block: str, theme: str, title: str, content: str) -> Path:
        logger.debug(
            "Adding memory: block=%s, theme=%s, title=%s, content_len=%d",
            block,
            theme,
            title,
            len(content),
        )
        try:
            note_path = self.memory.add_memory(block, theme, title, content)
            if self.store:
                self.store.save(self.memory.to_dict())
            logger.info("Memory entry saved: %s", note_path)
            return note_path
        except Exception as e:
            logger.error("Failed to add memory: %s", e, exc_info=True)
            raise

    def search(
        self,
        query: str,
        top_k: int = 5,
        filters: "SearchFilters | None" = None,
    ) -> list[MemoryEntry]:
        logger.debug("Searching: query=%s, top_k=%d, filters=%s", query, top_k, filters)
        try:
            results = self.memory.search(query, top_k=top_k, filters=filters)
            logger.debug("Search returned %d results", len(results))
            return results
        except Exception as e:
            logger.error("Search failed: %s", e, exc_info=True)
            raise

    def list_blocks(self) -> dict[str, set[str]]:
        return self.memory.list_blocks()

    def chat(
        self,
        prompt: str,
        top_k: int = 3,
        save_dialog: bool = True,
        history: list[dict[str, str]] | None = None,
    ) -> str:
        logger.debug(
            "Starting chat: prompt_len=%d, top_k=%d, save_dialog=%s, history_len=%d",
            len(prompt),
            top_k,
            save_dialog,
            len(history) if history else 0,
        )
        try:
            self.sync()
            context_entries = self.search(prompt, top_k=top_k)
            logger.debug("Chat context retrieved: %d entries", len(context_entries))

            prompt_with_context = self._build_chat_prompt(
                prompt, context_entries, history
            )
            logger.debug("Generating response...")
            response = self.text_model.generate(prompt_with_context)
            logger.debug("Response generated: %d chars", len(response))

            if save_dialog:
                title = prompt[:80].strip().replace("\n", " ")
                title = title if title else "Chat message"
                self.add_memory(
                    block="Dialogue",
                    theme="Chat",
                    title=f"Chat - {title}",
                    content=f"User: {prompt}\n\nAssistant: {response}",
                )
                logger.debug("Chat dialog saved")
            return response
        except Exception as e:
            logger.error("Chat failed: %s", e, exc_info=True)
            raise

    def _build_chat_prompt(
        self,
        prompt: str,
        context_entries: Iterable[MemoryEntry],
        history: list[dict[str, str]] | None = None,
    ) -> str:
        sections = ["You are an autonomous assistant with access to personal memory."]
        if context_entries:
            sections.append("Relevant memory entries:")
            for entry in context_entries:
                sections.append(
                    f"- [{entry.block}/{entry.theme}/{entry.title}] {entry.content}"
                )
        if history:
            sections.append("\nRecent conversation:")
            for msg in history:
                role = msg.get("role", "user").capitalize()
                content = msg.get("content", "")
                sections.append(f"{role}: {content}")
        sections.append("\nUser request:")
        sections.append(prompt)
        return "\n".join(sections)
