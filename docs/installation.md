# Установка

## Требования

- Python 3.11+
- FFmpeg (для транскрибации аудио)
- Опционально: GPU с CUDA (для ускорения Whisper)

## Установка из PyPI

```bash
pip install obsidian-assist
```

## Установка из исходников

```bash
git clone https://github.com/yourusername/obsidian-ai-assistant.git
cd obsidian-ai-assistant
pip install -e ".[local]"
```

## Dev-установка

```bash
pip install -e ".[dev]"
pre-commit install
```

## Проверка установки

```bash
python -m obsidian_assistant.cli --help
```
