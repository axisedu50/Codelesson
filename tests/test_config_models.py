from codelesson.config import (
    DEFAULT_EXCLUDE_PATTERNS,
    DEFAULT_INCLUDE_PATTERNS,
    DEFAULT_MAX_ABSTRACTIONS,
    DEFAULT_MAX_FILE_SIZE,
    TutorialSettings,
)
from codelesson.exceptions import CodelessonError, CrawlError, LLMError
from codelesson.models import Abstraction, ChapterMetadata, Relationship, SourceFile


def test_tutorial_settings_defaults():
    settings = TutorialSettings(local_dir=".")
    assert settings.max_file_size == DEFAULT_MAX_FILE_SIZE
    assert settings.language == "english"
    assert settings.max_abstractions == DEFAULT_MAX_ABSTRACTIONS
    assert settings.use_cache is True
    assert "*.py" in settings.include_patterns
    assert "*tests/*" in settings.exclude_patterns
    # Mutating one instance should not mutate global defaults
    settings.include_patterns.add("*.rs")
    assert "*.rs" not in DEFAULT_INCLUDE_PATTERNS
    assert ".git/*" in DEFAULT_EXCLUDE_PATTERNS


def test_models_and_exception_hierarchy():
    src = SourceFile(path="a.py", content="x = 1")
    abstr = Abstraction(name="Core", description="Main logic", files=[0])
    rel = Relationship(source=0, target=1, label="Uses")
    meta = ChapterMetadata(number=1, title="Core", filename="01_core.md")

    assert src.path == "a.py"
    assert abstr.files == [0]
    assert rel.label == "Uses"
    assert meta.filename == "01_core.md"
    assert issubclass(CrawlError, CodelessonError)
    assert issubclass(LLMError, CodelessonError)
