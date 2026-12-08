"""Shared pytest fixtures for Codelesson tests."""

import pytest


@pytest.fixture
def sample_files_data():
    """Return a minimal list of (path, content) tuples."""
    return [
        ("app/main.py", "def main():\n    print('hello')\n"),
        ("app/store.py", "class Store:\n    pass\n"),
        ("README.md", "# Sample App\n"),
    ]
