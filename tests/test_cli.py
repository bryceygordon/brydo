"""
Tests for the command-line interface.
"""
from datetime import date
from click.testing import CliRunner
from otm import cli

def test_process_command(tmp_path, mocker):
    """
    Tests the 'process' command of the CLI.
    """
    # Mock date so the output is predictable
    mock_today = date(2025, 8, 20)
    mock_date = mocker.patch('src.parser.date')
    mock_date.today.return_value = mock_today

    # Setup a dummy todo.txt file
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\na task\n###---todo end---###")
    
    runner = CliRunner()
    # It's good practice to isolate the filesystem to avoid side effects
    with runner.isolated_filesystem(temp_dir=tmp_path):
        result = runner.invoke(cli, ['process', '--file', str(todo_file)])

        assert result.exit_code == 0
        assert "Processing" in result.output
        assert "Done." in result.output
        
        # Check that the file was modified (creation date was added)
        updated_content = todo_file.read_text()
        assert "c:2025-08-20" in updated_content

def test_list_command_with_tag_filter(tmp_path):
    """
    Tests the 'list' command with the --tag filter.
    """
    # ... (this test remains the same)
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
    """
    Tests that the 'add' command appends a task to the file.
    """
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\n###---todo end---###\n")
    
    runner = CliRunner()
    result = runner.invoke(cli, ['add', 'A new test task', '--file', str(todo_file)])
    
    assert result.exit_code == 0
    assert "Added task" in result.output
    
    content = todo_file.read_text()
    assert "A new test task" in content
    assert "A new test task\n###---todo end---###" in content

def test_done_command(tmp_path, mocker):
    """
    Tests that the 'done' command marks a task as complete.
    """
    mock_today = date(2025, 8, 20)
    mocker.patch('src.parser.date.today', return_value=mock_today)
    
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\n1 an existing task\n###---todo end---###\n")
    
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        result = runner.invoke(cli, ['done', '1', '--file', str(todo_file)])

        assert result.exit_code == 0
        assert "Marked task #1 as done." in result.output
        
        content = todo_file.read_text()
        assert "x 1 an existing task" in content

