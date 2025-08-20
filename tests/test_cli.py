"""
Tests for the command-line interface.
"""
from click.testing import CliRunner
from otm import cli

def test_process_command(tmp_path):
    """
    Tests the 'process' command of the CLI.
    """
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
    assert "c:2025-08-20" in updated_content # Assuming today's date from previous tests
