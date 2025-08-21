"""
Tests for the Config class in otm/config.py.
"""
import pytest
from otm.config import Config

def test_config_loads_successfully(tmp_path):
    todo_content = "###---todo---###\na task\n###---todo end---###"
    p = tmp_path / "todo.txt"
    p.write_text(todo_content)
    config = Config(filepath=p)
    assert config.filepath == p
    assert config.tasks_raw == ["a task"]

def test_config_raises_error_if_file_not_found():
    with pytest.raises(FileNotFoundError):
        Config(filepath="non_existent_file.txt")
