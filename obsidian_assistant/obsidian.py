from __future__ import annotations

from pathlib import Path
from typing import Optional

from .utils import make_frontmatter, slugify


class VaultError(Exception):
    pass


class ObsidianVault:
    def __init__(self, vault_path: Path, memory_root: Optional[Path] = None) -> None:
        self.vault_path = vault_path.expanduser().resolve()
        if not self.vault_path.exists() or not self.vault_path.is_dir():
            raise VaultError(f"Obsidian vault path does not exist: {self.vault_path}")

        self.memory_root = (
            memory_root.expanduser().resolve()
            if memory_root is not None
            else self.vault_path / "AI-Memory"
        )
        self.memory_root.mkdir(parents=True, exist_ok=True)

    def list_notes(self) -> list[Path]:
        return [
            path
            for path in self.vault_path.rglob("*.md")
            if ".obsidian" not in path.parts
        ]

    def read_note(self, path: Path) -> str:
        full_path = self.vault_path.joinpath(path) if not path.is_absolute() else path
        if not full_path.exists():
            raise FileNotFoundError(f"Note not found: {full_path}")
        return full_path.read_text(encoding="utf-8")

    def write_note(self, relative_path: Path, content: str) -> Path:
        note_path = self.vault_path.joinpath(relative_path)
        note_path.parent.mkdir(parents=True, exist_ok=True)
        note_path.write_text(content, encoding="utf-8")
        return note_path

    def create_memory_note(self, block: str, theme: str, title: str, text: str) -> Path:
        folder = self.memory_root / Path(slugify(block)) / Path(slugify(theme))
        note_name = f"{slugify(title)}.md"
        metadata = {
            "block": block,
            "theme": theme,
            "title": title,
        }
        content = make_frontmatter(metadata) + text.strip() + "\n"
        return self.write_note(folder / note_name, content)

    def ensure_memory_root(self) -> Path:
        self.memory_root.mkdir(parents=True, exist_ok=True)
        return self.memory_root
