"""
Tests for the command-line interface.
"""
from datetime import date
from click.testing import CliRunner
from otm.cli import cli
import os
import pytest

@pytest.fixture
def mock_home_dir(mocker, tmp_path):
    """Mocks pathlib.Path.home() to use the test's temp directory."""
    # Patch the method that BrydoConfig actually uses to find the home dir
    mocker.patch('otm.brydo_config.Path.home', return_value=tmp_path)
    return tmp_path

def test_init_command(mock_home_dir, tmp_path):
    runner = CliRunner()
    todo_file = tmp_path / "todo.txt"

    # Test non-interactively by providing the correct --path option
    result = runner.invoke(cli, ['init', '--path', str(todo_file)])

    # Use a simple, single-line assertion. Pytest will print the output on failure.
    assert result.exit_code == 0, result.output

    # Check for the expected success message with the full path
    assert f"✅ Created todo file at {str(todo_file)}" in result.output
    assert todo_file.exists()

    # Test running init again to ensure it reports the file exists
    result_rerun = runner.invoke(cli, ['init', '--path', str(todo_file)])
    assert "already exists" in result_rerun.output

def test_process_command(mock_home_dir, tmp_path, mocker):
    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_date = mocker.patch('otm.parser.date')
    mocked_date.today.return_value = mock_today

    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\na task\n###---todo end---###")
    runner = CliRunner()
    result = runner.invoke(cli, ['process', str(todo_file)])
    assert result.exit_code == 0
    updated_content = todo_file.read_text()
    assert "1 a task" in updated_content

def test_done_command(mock_home_dir, tmp_path, mocker):
    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_parser_date = mocker.patch('otm.parser.date')
    mocked_parser_date.today.return_value = mock_today
    mocked_processor_date = mocker.patch('otm.processor.date')
    mocked_processor_date.today.return_value = mock_today
    
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\nan existing task\n###---todo end---###\n")
    runner = CliRunner()
    runner.invoke(cli, ['process', str(todo_file)])
    
    result = runner.invoke(cli, ['done', '1', str(todo_file)])
    assert result.exit_code == 0
    updated_content = todo_file.read_text()
    assert "x 1 an existing task" in updated_content
