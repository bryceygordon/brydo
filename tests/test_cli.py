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
    # CORRECTED MOCK: Apply the robust pattern for mocking date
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
    
    # CORRECTED ASSERTIONS: Check for substrings to make the test robust
    # against table formatting changes.
    output = result.output
    assert "A task for" in output
    assert "Another" in output # Check for parts of the second task's description
    assert "@work" in output
    assert "@home" not in output
