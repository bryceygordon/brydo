"""
Tests for the command-line interface.
"""
from datetime import date
from click.testing import CliRunner
from otm.cli import cli
import os
import pytest

@pytest.fixture(autouse=True)
def mock_home_dir(mocker, tmp_path):
    """Mocks os.path.expanduser to use the test's temp directory."""
    def mock_expanduser(path):
        if path.startswith('~'):
            return os.path.join(tmp_path, path[2:])
        return path
    mocker.patch('otm.cli.os.path.expanduser', side_effect=mock_expanduser)
    return tmp_path

def test_init_command(tmp_path):
    runner = CliRunner()
    # With the refactor, this now correctly uses the mocked home dir
    result = runner.invoke(cli, ['init'])
    assert result.exit_code == 0
    assert "Created a new file" in result.output
    assert os.path.exists(tmp_path / 'todo.txt')
    result_rerun = runner.invoke(cli, ['init'])
    assert "already exists" in result_rerun.output

def test_process_command(tmp_path, mocker):
    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_date = mocker.patch('otm.parser.date')
    mocked_date.today.return_value = mock_today

    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\na task\n###---todo end---###")
    runner = CliRunner()
    result = runner.invoke(cli, ['process', '--file', str(todo_file)])
    assert result.exit_code == 0
    updated_content = todo_file.read_text()
    assert "1 a task" in updated_content

def test_done_command(tmp_path, mocker):
    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_parser_date = mocker.patch('otm.parser.date')
    mocked_parser_date.today.return_value = mock_today
    mocked_processor_date = mocker.patch('otm.processor.date')
    mocked_processor_date.today.return_value = mock_today
    
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\nan existing task\n###---todo end---###\n")
    runner = CliRunner()
    runner.invoke(cli, ['process', '--file', str(todo_file)])
    
    result = runner.invoke(cli, ['done', '1', '--file', str(todo_file)])
    assert result.exit_code == 0
    updated_content = todo_file.read_text()
    assert "x 1 an existing task" in updated_content
