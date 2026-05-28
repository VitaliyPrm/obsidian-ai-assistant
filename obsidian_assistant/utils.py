from __future__ import annotations

import re
import unicodedata

# Простая транслитерация кириллицы → латиница
_CYRILLIC_TO_LATIN = str.maketrans(
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
    "abvgdeejzijklmnoprstufhzcss_y_euaABVGDEEJZIJKLMNOPRSTUFHZCSS_Y_EUA",
)


def slugify(text: str) -> str:
    # Транслитерируем кириллицу
    text = text.translate(_CYRILLIC_TO_LATIN)
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^a-zA-Z0-9_\- ]+", "", ascii_text).strip().lower()
    return re.sub(r"[\s]+", "-", cleaned)


def make_frontmatter(metadata: dict[str, str]) -> str:
    lines = ["---"]
    for key, value in metadata.items():
        lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"
