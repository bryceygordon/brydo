"""
Tests for the Config class in src.config.
"""
import pytest
from src.config import Config

def test_config_loads_successfully(tmp_path):
    """
    Tests that the Config class initializes correctly when todo.txt exists.
    """
    # Create a dummy todo.txt file with a todo section
    todo_content = "###---todo---###\na task\n###---todo end---###"
    p = tmp_path / "todo.txt"
    p.write_text(todo_content)

    # Initialize Config with the path to the dummy file
    config = Config(filepath=p)
    assert config.filepath == p
    assert config.tasks_raw == ["a task"]

def test_config_raises_error_if_file_not_found():
    """
    Tests that Config raises FileNotFoundError if the todo.txt file doesn't exist.
    """
    with pytest.raises(FileNotFoundError):
        Config(filepath="non_existent_file.txt")

