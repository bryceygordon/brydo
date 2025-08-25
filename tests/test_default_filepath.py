#!/usr/bin/env python3
"""
Test script to verify all CLI commands work with default filepath
"""

import pytest
from click.testing import CliRunner
from otm.cli import cli
import tempfile
import os

def test_all_commands_use_default_filepath(mocker, tmp_path):
    """Test that all commands work without explicit filepath argument"""
    
    # Mock the get_default_todo_path to return our test file
    test_file = tmp_path / "test_todo.txt"
    test_file.write_text("""###---todo---###
Test task @work p:2
###---todo end---###
###---ghosts---###
###---ghosts end---###
###---default values---###
validation_enabled: false
###---default values end---###
""")
    
    mocker.patch('otm.cli.get_default_todo_path', return_value=str(test_file))
    mocker.patch('otm.parser.date')
    mocker.patch('otm.processor.date')
    
    runner = CliRunner()
    
    # Test process command without filepath
    result = runner.invoke(cli, ['process'])
    print(f"Process result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"process failed: {result.output}"
    
    # Test list command without filepath  
    result = runner.invoke(cli, ['list'])
    print(f"List result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"list failed: {result.output}"
    
    # Test add command without filepath
    result = runner.invoke(cli, ['add', 'New test task'])
    print(f"Add result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"add failed: {result.output}"
    
    # Test done command without filepath (mark task 1 as done)
    result = runner.invoke(cli, ['done', '1'])
    print(f"Done result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"done failed: {result.output}"
    
    # Test validate command without filepath
    result = runner.invoke(cli, ['validate'])
    print(f"Validate result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"validate failed: {result.output}"
    
    print("✅ All commands successfully use default filepath!")

if __name__ == "__main__":
    # Run the test directly
    import pytest
    pytest.main([__file__, "-v"])
