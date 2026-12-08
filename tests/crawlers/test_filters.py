from codelesson.crawlers.filters import (
    is_dir_excluded,
    is_gitignored,
    load_gitignore_spec,
    normalize_path,
    normalize_patterns,
    should_include_file,
)


def test_normalize_and_glob_matching():
    assert normalize_path("pkg\\sub\\mod.py") == "pkg/sub/mod.py"
    assert normalize_patterns("*.py") == {"*.py"}
    assert should_include_file(
        "src\\app.py",
        include_patterns={"*.py"},
        exclude_patterns={"*tests/*"},
    )
    assert not should_include_file(
        "tests\\test_app.py",
        include_patterns={"*.py"},
        exclude_patterns={"*tests/*"},
    )
    assert is_dir_excluded("pkg\\tests", "tests", {"*tests/*"})


def test_gitignore_loading(tmp_path):
    (tmp_path / ".gitignore").write_text("*.log\nbuild/\n", encoding="utf-8")
    spec = load_gitignore_spec(str(tmp_path))
    assert spec is not None
    assert is_gitignored("app.log", spec)
    assert is_gitignored("build", spec, is_dir=True)
    assert not is_gitignored("main.py", spec)
