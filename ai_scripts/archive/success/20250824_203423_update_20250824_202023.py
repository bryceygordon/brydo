#!/usr/bin/env python3
"""
AI Sync Update Script: Implement CLI Query Command Integration

This script adds the `bd query` command to the CLI with support for:
- --query flag for direct query strings
- --saved flag for saved query names
- --list flag to show available queries

Expected outcome: CLI query command should work and tests should pass.
"""

import os
import subprocess
from pathlib import Path

def main():
    """Implement CLI query command integration."""
    
    print("🚀 Implementing CLI Query Command Integration (Feature 7.5)")
    
    # Step 1: Add the query command to cli.py
    print("📝 Adding query command to src/otm/cli.py...")
    
    cli_file_path = Path("src/otm/cli.py")
    
    # Read current CLI content
    with open(cli_file_path, 'r') as f:
        cli_content = f.read()
    
    # Find where to add the new command - after the last command definition
    # Look for the pattern of existing commands to find insertion point
    insertion_point = cli_content.rfind('@cli.command()')
    if insertion_point == -1:
        # If no commands found, add after imports
        insertion_point = cli_content.rfind('import')
        insertion_point = cli_content.find('\n', insertion_point) + 1
    else:
        # Find the end of the last command function
        next_def = cli_content.find('\ndef ', insertion_point)
        if next_def != -1:
            # Find the end of this function (next @cli.command or end of file)
            next_command = cli_content.find('@cli.command()', next_def)
            if next_command != -1:
                insertion_point = next_command
            else:
                insertion_point = len(cli_content)
        else:
            insertion_point = len(cli_content)
    
    # The query command implementation
    query_command_code = '''

@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List all available saved queries')
def query(query, saved, list_queries):
    """Execute advanced queries against tasks."""
    from otm.config import Config
    from otm.parser import Parser
    from otm.query import QueryParser, QueryExecutor, SavedQueryManager
    from otm.display import display_tasks
    
    try:
        # Load configuration and tasks
        config = Config()
        parser = Parser()
        tasks = parser.parse_file(config.filepath)
        
        # Handle --list flag
        if list_queries:
            if not config.queries_config:
                click.echo("No saved queries found.")
                click.echo("Add queries to your todo.txt file in a ###---queries---### section.")
                return
            
            click.echo("Available saved queries:")
            saved_manager = SavedQueryManager(config.queries_config)
            for query_name in saved_manager.list_queries():
                description = saved_manager.get_description(query_name)
                click.echo(f"  {query_name}: {description}")
            return
        
        # Validate input - exactly one of --query or --saved must be provided
        if not query and not saved:
            click.echo("Error: Must specify either --query or --saved option.")
            click.echo("Use 'bd query --help' for usage information.")
            return
        
        if query and saved:
            click.echo("Error: Cannot specify both --query and --saved options.")
            click.echo("Use 'bd query --help' for usage information.")
            return
        
        # Get the query string
        if saved:
            # Use saved query
            if not config.queries_config:
                click.echo("Error: No saved queries found in configuration.")
                return
            
            saved_manager = SavedQueryManager(config.queries_config)
            try:
                query_string = saved_manager.get_query(saved)
                click.echo(f"Executing saved query '{saved}': {saved_manager.get_description(saved)}")
            except KeyError as e:
                click.echo(f"Error: {e}")
                return
        else:
            # Use direct query
            query_string = query
            click.echo(f"Executing query: {query_string}")
        
        # Parse and execute the query
        query_parser = QueryParser()
        query_executor = QueryExecutor()
        
        try:
            query_ast = query_parser.parse(query_string)
            results = query_executor.execute(query_ast, tasks)
            
            # Display results
            if results:
                click.echo(f"\\nFound {len(results)} matching task(s):")
                click.echo("-" * 40)
                display_tasks(results)
            else:
                click.echo("\\nNo tasks match the query.")
        
        except Exception as e:
            click.echo(f"Error executing query: {e}")
            click.echo("Check your query syntax and try again.")
    
    except Exception as e:
        click.echo(f"Error: {e}")
'''
    
    # Insert the command into the file
    updated_cli_content = cli_content[:insertion_point] + query_command_code + cli_content[insertion_point:]
    
    with open(cli_file_path, 'w') as f:
        f.write(updated_cli_content)
    
    print("✅ Query command added to cli.py")
    
    # Step 2: Update the CLI integration tests
    print("📝 Updating tests/test_query_engine.py CLI integration tests...")
    
    test_file_path = Path("tests/test_query_engine.py")
    
    # Read current test content
    with open(test_file_path, 'r') as f:
        test_content = f.read()
    
    # Replace the placeholder CLI integration test class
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
        todo_file.write_text("###---todo---###\\nTask 1\\n###---todo end---###")
        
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
    
    # Replace the placeholder test class
    import re
    pattern = r"class TestCLIIntegration:.*?pass"
    test_content = re.sub(pattern, new_cli_integration_tests, test_content, flags=re.DOTALL)
    
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    print("✅ CLI integration tests updated")
    
    # Step 3: Run the CLI integration tests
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
        print(f"\n⚠️  CLI integration tests failed (exit code: {result.returncode})")
        print("🔧 May need to debug the implementation")
    
    # Step 4: Test the CLI command manually to ensure it works
    print("\n🧪 Testing CLI command manually...")
    
    # Create a temporary test file for manual testing
    test_todo_path = Path("test_todo_temp.txt")
    test_content = """###---todo---###
1 Urgent work task @work p:4
2 Regular work task @work p:2
3 Home task @home p:1
###---todo end---###

###---queries---###
urgent_work:
  query: "WHERE tag = 'work' AND priority > 3"
  description: "Urgent work items"
###---queries end---###"""
    
    with open(test_todo_path, 'w') as f:
        f.write(test_content)
    
    # Test direct query
    print("Testing: bd query --query \"WHERE tag = 'work'\"")
    cli_result = subprocess.run(['python', '-m', 'otm.cli', 'query', '--query', "WHERE tag = 'work'"], 
                               cwd=Path.cwd(), capture_output=True, text=True)
    print(f"Exit code: {cli_result.returncode}")
    if cli_result.stdout:
        print("STDOUT:")
        print(cli_result.stdout)
    
    # Clean up
    if test_todo_path.exists():
        test_todo_path.unlink()
    
    # Run full test suite
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite passes")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        print("⚠️  Full test suite has issues")
        print("Output:")
        print(full_result.stdout[-500:])  # Last 500 chars

if __name__ == "__main__":
    main()
