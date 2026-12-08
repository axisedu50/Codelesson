import pytest

from codelesson.exceptions import ResponseParseError
from codelesson.parsing.index_parser import (
    parse_indexed_entry,
    validate_index_bounds,
)
from codelesson.parsing.yaml_extract import (
    extract_yaml_block,
    parse_yaml_response,
)


def test_extract_and_parse_yaml():
    raw = "Here you go:\n```yml\n- 0 # First\n- 1 # Second\n```"
    assert extract_yaml_block(raw) == "- 0 # First\n- 1 # Second"
    assert parse_yaml_response(raw) == [0, 1]
    assert parse_yaml_response("key: value") == {"key": "value"}


def test_parse_yaml_errors():
    with pytest.raises(ResponseParseError):
        parse_yaml_response("   ")
    with pytest.raises(ResponseParseError):
        parse_yaml_response("```yaml\n: [unclosed\n```")


def test_index_parsing_and_bounds():
    assert parse_indexed_entry("3 # app/main.py") == 3
    assert parse_indexed_entry(0) == 0
    assert validate_index_bounds(2, 5) == 2
    with pytest.raises(ResponseParseError):
        parse_indexed_entry("abc # bad")
    with pytest.raises(ResponseParseError):
        validate_index_bounds(5, 5)
