# Codelesson

Codelesson turns any GitHub repository or local codebase into a structured, beginner-friendly Markdown tutorial complete with architectural diagrams.

## Features

- **GitHub & Local Crawling:** Fetch source files from public/private GitHub URLs, SSH clones, or local directories while respecting `.gitignore` and glob filters.
- **Automated Abstraction Discovery:** Identify the core concepts and map them to relevant files.
- **Relationship Diagrams:** Generate Mermaid flowcharts visualizing how components interact.
- **Multi-Language Output:** Generate tutorials in English or other target languages.
- **Response Caching:** Reuse cached LLM responses across runs to save time and tokens.

## Quickstart

```bash
pip install -r requirements.txt
cp .env.sample .env
python main.py --dir /path/to/repo
```

## Development

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```
