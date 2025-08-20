"""
Tests for the command-line interface.
"""
from datetime import date
from click.testing import CliRunner
from otm import cli
import os

def test_init_command(tmp_path):
    """
    Tests that the 'init' command creates a new todo file.
    """
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        result = runner.invoke(cli, ['init'])
        assert result.exit_code == 0
        assert "Created a new file" in result.output
        assert os.path.exists('todo.txt')
        
        # Test that it doesn't overwrite an existing file
        result_rerun = runner.invoke(cli, ['init'])
        assert "already exists" in result_rerun.output

def test_process_command_with_backup(tmp_path):
    """
    Tests that the --backup flag creates a .bak file.
    """
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\na task\n###---todo end---###")
    
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        result = runner.invoke(cli, ['process', '--file', str(todo_file), '--backup'])
        assert result.exit_code == 0
        assert os.path.exists(f"{todo_file}.bak")

# ... (other tests remain the same)
def test_process_command(tmp_path, mocker):
    mock_today = date(2025, 8, 20)
    mocker.patch('src.parser.date.today', return_value=mock_today)
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\na task\n###---todo end---###")
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        result = runner.invoke(cli, ['process', '--file', str(todo_file)])
        assert result.exit_code == 0
        updated_content = todo_file.read_text()
        assert "1 a task" in updated_content

def test_list_command_with_tag_filter(tmp_path):
    todo_content = ["###---todo---###", "A task for @work", "###---todo end---###"]
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("\n".join(todo_content))
    runner = CliRunner()
    result = runner.invoke(cli, ['list', '--file', str(todo_file), '--tag', 'work'])
    assert result.exit_code == 0
    assert "@work" in result.output

def test_add_command(tmp_path):
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\n###---todo end---###\n")
    runner = CliRunner()
    result = runner.invoke(cli, ['add', 'A new test task', '--file', str(todo_file)])
    assert result.exit_code == 0
    assert "A new test task" in todo_file.read_text()

def test_done_command(tmp_path, mocker):
    mocker.patch('src.parser.date.today')
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\nan existing task\n###---todo end---###\n")
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        result = runner.invoke(cli, ['done', '1', '--file', str(todo_file)])
        assert result.exit_code == 0
        assert "x 1 an existing task" in todo_file.read_text()
