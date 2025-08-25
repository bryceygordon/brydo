#!/usr/bin/env python3
"""
Fixes a test fixture bug that caused a mock home directory to leak
into the application's runtime.

- Modifies the `mock_home_dir` fixture in `tests/test_cli.py`.
- Removes `autouse=True` to prevent the mock from running globally.
- Updates the mock to patch `pathlib.Path.home`, which is what the
  application actually uses to find the home directory.
- Updates test functions to explicitly request the fixture.
"""
import os
import re
import shutil
import subprocess

def fix_test_mock_leak():
    """
    Rewrites the test file to correctly isolate the home directory mock.
    """
    file_to_patch = "tests/test_cli.py"
    backup_path = f"{file_to_patch}.ai_backup_mock_fix"

    print(f"--- Fixing test mock leak in {file_to_patch} ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Define the fully corrected content for the test file
    corrected_content = r\"\"\"\"\"\"
Tests for the command-line interface.
\"\"\"
from datetime import date
from click.testing import CliRunner
from otm.cli import cli
import os
import pytest

@pytest.fixture
def mock_home_dir(mocker, tmp_path):
    \"\"\"Mocks pathlib.Path.home() to use the test's temp directory.\"\"\"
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
\"\"\"

    # 3. Write the corrected content to the file
    try:
        with open(file_to_patch, 'w', encoding='utf-8') as f:
            f.write(corrected_content)
        print(f"✅ Successfully overwrote {file_to_patch} with corrected test setup.")
    except Exception as e:
        print(f"❌ An error occurred during file write: {e}")
        return

    # 4. Verify the fix by running the test suite
    print("\n--- Verifying fix by running the full test suite ---")
    try:
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("✅✅✅ SUCCESS! All tests passed with the corrected mock setup.")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ Test verification failed.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    fix_test_mock_leak()
