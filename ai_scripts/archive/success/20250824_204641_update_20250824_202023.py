#!/usr/bin/env python3
"""
AI Sync Update Script: Rewrite Query Function Cleanly

The previous approach failed to find the expected markers. This script will
rewrite the entire query function with the correct get_tasks() usage.

Expected outcome: CLI integration tests should pass.
"""

import os
import subprocess
from pathlib import Path

def main():
    """Rewrite the query function completely with correct API usage."""
    
    print("🔧 Rewriting Query Function Cleanly")
    
    cli_file_path = Path("src/otm/cli.py")
    
    with open(cli_file_path, 'r') as f:
        cli_content = f.read()
    
    print("📝 Locating and replacing query function...")
    
    # Find the start and end of the query function
    query_start = cli_content.find('@cli.command()')
    if query_start == -1:
        print("❌ Could not find @cli.command() decorator")
        return
    
    # Look for the query function specifically (there might be multiple commands)
    query_func_start = cli_content.find('def query(', query_start)
    if query_func_start == -1:
        print("❌ Could not find query function")
        return
    
    # Find the next function or end of file to determine where query function ends
    next_command_start = cli_content.find('@cli.command()', query_func_start)
    next_function_start = cli_content.find('\ndef ', query_func_start + 10)
    
    # Choose the earlier of the two (or end of file if neither found)
    if next_command_start != -1 and next_function_start != -1:
        query_end = min(next_command_start, next_function_start)
    elif next_command_start != -1:
        query_end = next_command_start
    elif next_function_start != -1:
        query_end = next_function_start
    else:
        query_end = len(cli_content)
    
    # Find the @cli.command() decorator that belongs to the query function
    query_decorator_start = cli_content.rfind('@cli.command()', 0, query_func_start)
    
    print(f"📍 Found query function from position {query_decorator_start} to {query_end}")
    
    # The complete new query function with correct API usage
    new_query_function = '''@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List all available saved queries')
def query(query, saved, list_queries):
    """Execute advanced queries against tasks."""
    try:
        # Load tasks using the existing get_tasks function
        from otm.core import get_tasks
        from otm.config import Config
        from otm.query import QueryParser, QueryExecutor, SavedQueryManager
        from otm.display import display_tasks
        
        tasks = get_tasks('todo.txt')
        config = Config('todo.txt')
        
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
    
    # Replace the entire query function
    new_cli_content = cli_content[:query_decorator_start] + new_query_function + cli_content[query_end:]
    
    with open(cli_file_path, 'w') as f:
        f.write(new_cli_content)
    
    print("✅ Query function completely rewritten")
    
    # Test the CLI integration
    print("\\n🧪 Testing single CLI integration test...")
    result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_direct_query'], 
                          capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ SUCCESS: Single CLI test passes!")
        
        # Run all CLI tests
        print("\\n🧪 Running all CLI integration tests...")
        all_cli_result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration'], 
                                      capture_output=True, text=True)
        
        if all_cli_result.returncode == 0:
            print("✅ SUCCESS: All CLI integration tests pass!")
            print(f"📊 All 5 CLI tests passed")
        else:
            print(f"⚠️  Some CLI tests failing (exit code: {all_cli_result.returncode})")
            # Show which specific tests failed
            failed_tests = [line for line in all_cli_result.stdout.split('\\n') if 'FAILED' in line]
            for failed in failed_tests[:3]:  # First 3 failures
                print(f"  {failed}")
                
    else:
        print(f"⚠️  Single test failing (exit code: {result.returncode})")
        
        # Show the specific error
        if "assert" in result.stdout:
            assert_lines = [line for line in result.stdout.split('\\n') if 'assert' in line]
            if assert_lines:
                print(f"🐛 Assertion: {assert_lines[0].strip()}")
        
        if "Error:" in result.stdout:
            error_lines = [line for line in result.stdout.split('\\n') if 'Error:' in line]
            if error_lines:
                print(f"🐛 Error: {error_lines[0].strip()}")
    
    # Run full test suite
    print("\\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q', '--tb=no'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite passes")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        # Show summary
        lines = full_result.stdout.strip().split('\\n')
        summary_line = lines[-1] if lines else "No summary"
        print(f"📊 {summary_line}")

if __name__ == "__main__":
    main()
