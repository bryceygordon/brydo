#!/usr/bin/env python3
"""
AI Sync Update Script: Fix Test File Syntax Error

The previous script introduced syntax errors in the test file with unterminated strings.
This script fixes the syntax errors by properly escaping the test content.

Expected outcome: Tests should run without syntax errors.
"""

import os
import subprocess
from pathlib import Path

def main():
    """Fix the test file syntax errors."""
    
    print("🔧 Fixing Test File Syntax Errors")
    
    # Read the current test file
    test_file_path = Path("tests/test_query_engine.py")
    
    with open(test_file_path, 'r') as f:
        test_content = f.read()
    
    print("📝 Test file has syntax errors, fixing string literals...")
    
    # Let's rewrite the CLI integration test class with proper string escaping
    new_cli_integration_tests = '''class TestCLIIntegration:
    """Tests CLI integration for query commands."""

    def test_query_command_with_direct_query(self, tmp_path, monkeypatch):
        """
        The query command should execute direct queries via --query flag.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a test todo.txt file
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Work task @work p:3
Home task @home p:1
###---todo end---###"""
        todo_file.write_text(todo_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        # Run the query command
        runner = CliRunner()
        result = runner.invoke(cli, ['query', '--query', "WHERE tag = 'work'"])
        
        assert result.exit_code == 0
        assert "Work task" in result.output
        assert "Home task" not in result.output

    def test_query_command_with_saved_query(self, tmp_path, monkeypatch):
        """
        The query command should execute saved queries via --saved flag.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a test todo.txt file with saved query
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Work task @work p:4
Home task @home p:1
###---todo end---###

###---queries---###
urgent_work:
  query: "WHERE tag = 'work' AND priority > 3"
  description: "Urgent work items"
###---queries end---###"""
        todo_file.write_text(todo_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        # Run the saved query command
        runner = CliRunner()
        result = runner.invoke(cli, ['query', '--saved', 'urgent_work'])
        
        assert result.exit_code == 0
        assert "Work task" in result.output
        assert "Home task" not in result.output
        assert "urgent_work" in result.output

    def test_query_command_lists_available_queries(self, tmp_path, monkeypatch):
        """
        The query command should list available queries with --list flag.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a test todo.txt file with saved queries
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Task 1
###---todo end---###

###---queries---###
urgent_work:
  query: "WHERE priority > 3"
  description: "Urgent work items"
stale_tasks:
  query: "WHERE description LIKE '%old%'"
  description: "Tasks that might be stale"
###---queries end---###"""
        todo_file.write_text(todo_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        # Run the list command
        runner = CliRunner()
        result = runner.invoke(cli, ['query', '--list'])
        
        assert result.exit_code == 0
        assert "Available saved queries:" in result.output
        assert "urgent_work: Urgent work items" in result.output
        assert "stale_tasks: Tasks that might be stale" in result.output

    def test_query_command_error_handling(self, tmp_path, monkeypatch):
        """
        The query command should handle errors gracefully.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a minimal test todo.txt file
        todo_file = tmp_path / "todo.txt"
        todo_file.write_text("###---todo---###" + "\\n" + "Task 1" + "\\n" + "###---todo end---###")
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        runner = CliRunner()
        
        # Test missing arguments
        result = runner.invoke(cli, ['query'])
        assert result.exit_code == 0  # Click commands return 0 even for user errors
        assert "Must specify either --query or --saved" in result.output
        
        # Test both arguments provided
        result = runner.invoke(cli, ['query', '--query', 'test', '--saved', 'test'])
        assert result.exit_code == 0
        assert "Cannot specify both --query and --saved" in result.output
        
        # Test non-existent saved query
        result = runner.invoke(cli, ['query', '--saved', 'nonexistent'])
        assert result.exit_code == 0
        assert "No saved queries found" in result.output

    def test_query_command_no_results(self, tmp_path, monkeypatch):
        """
        The query command should handle queries that return no results.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a test todo.txt file
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Task without tags
###---todo end---###"""
        todo_file.write_text(todo_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        # Run a query that matches nothing
        runner = CliRunner()
        result = runner.invoke(cli, ['query', '--query', "WHERE tag = 'nonexistent'"])
        
        assert result.exit_code == 0
        assert "No tasks match the query" in result.output'''
    
    # Find where to replace the CLI integration class
    import re
    
    # Find the start and end of the TestCLIIntegration class
    cli_class_pattern = r"class TestCLIIntegration:.*?(?=\nclass|\n\n\ndef|\Z)"
    
    # Replace the entire class
    updated_content = re.sub(cli_class_pattern, new_cli_integration_tests, test_content, flags=re.DOTALL)
    
    print("📝 Writing corrected test file...")
    with open(test_file_path, 'w') as f:
        f.write(updated_content)
    
    print("✅ Test file syntax fixed")
    
    # Run the CLI integration tests
    print("\n🧪 Running CLI integration tests...")
    result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration'], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout)
    if result.stderr:
        print("STDERR:")  
        print(result.stderr)
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: All CLI integration tests are passing!")
    else:
        print(f"\n⚠️  Tests still failing (exit code: {result.returncode})")
    
    # Run full test suite
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite passes")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        print("⚠️  Full test suite still has issues")
        # Show summary line
        lines = full_result.stdout.split('\\n')
        for line in lines:
            if 'failed' in line or 'passed' in line or 'error' in line:
                print(f"  {line}")

if __name__ == "__main__":
    main()
