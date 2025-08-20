"""
Tests for the command-line interface.
"""
from click.testing import CliRunner
from otm import cli

def test_process_command(tmp_path, mocker):
    """
    Tests the 'process' command of the CLI.
    """
    # Mock date so the output is predictable
    mocker.patch('src.parser.date.today', return_value="2025-08-20")

    # Setup a dummy todo.txt file
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\na task\n###---todo end---###")
    
    runner = CliRunner()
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
    # Check that only the 'work' tasks are in the output
    assert "A task for @work" in result.output
    assert "Another @work task" in result.output
    # Check that the 'home' task is NOT in the output
    assert "A task for @home" not in result.output
