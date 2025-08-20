"""
Tests for the command-line interface.
"""
from datetime import date
from click.testing import CliRunner
from otm import cli

def test_process_command(tmp_path, mocker):
    mock_today = date(2025, 8, 20)
    mock_date = mocker.patch('src.parser.date')
    mock_date.today.return_value = mock_today
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\na task\n###---todo end---###")
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        result = runner.invoke(cli, ['process', '--file', str(todo_file)])
        assert result.exit_code == 0
        updated_content = todo_file.read_text()
        assert "1 a task" in updated_content # Check that numbering works
        assert "c:2025-08-20" in updated_content

def test_list_command_with_tag_filter(tmp_path):
    todo_content = [
        "###---todo---###",
        "A task for @work",
        "A task for @home",
        "Another @work task",
        "###---todo end---###"
    ]
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("\n".join(todo_content))
    runner = CliRunner()
    result = runner.invoke(cli, ['list', '--file', str(todo_file), '--tag', 'work'])
    assert result.exit_code == 0
    output = result.output
    assert "A task for" in output
    assert "Another" in output
    assert "@work" in output
    assert "@home" not in output

def test_add_command(tmp_path):
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\n###---todo end---###\n")
    runner = CliRunner()
    result = runner.invoke(cli, ['add', 'A new test task', '--file', str(todo_file)])
    assert result.exit_code == 0
    content = todo_file.read_text()
    assert "A new test task" in content

def test_done_command(tmp_path, mocker):
    """
    Tests that the 'done' command finds a task by its number and completes it.
    """
    mock_today = date(2025, 8, 20)
    mocker.patch('src.parser.date.today', return_value=mock_today)
    
    todo_file = tmp_path / "todo.txt"
    # This task will be assigned number 1 by the NumberingProcessor
    todo_file.write_text("###---todo---###\nan existing task\n###---todo end---###\n")
    
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        result = runner.invoke(cli, ['done', '1', '--file', str(todo_file)])

        assert result.exit_code == 0
        assert "Marked task #1 as done." in result.output
        
        content = todo_file.read_text()
        # Check that the final composed line has the 'x'
        assert "x 1 an existing task" in content
