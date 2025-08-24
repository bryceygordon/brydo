#!/usr/bin/env python3
"""
Fixes multiple logical bugs in the 'query' command within src/otm/cli.py.

This script replaces the entire 'query' command function with a new version that:
1.  Fixes an AttributeError when listing saved queries (--list).
2.  Correctly handles the KeyError for non-existent saved queries.
3.  Improves error reporting for easier debugging of any remaining issues.
"""
import os
import re
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if not os.path.exists(filepath):
        return
    backup_path = f"{filepath}.bak"
    shutil.copy2(filepath, backup_path)
    print(f"Created backup at {backup_path}")

def fix_query_command_logic(cli_path="src/otm/cli.py"):
    """
    Replaces the query command in the CLI file with a corrected version.
    """
    print(f"Attempting to fix query command logic in {cli_path}...")
    backup_file(cli_path)

    try:
        with open(cli_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {cli_path} not found.")
        return False

    # The full, corrected implementation of the query command
    corrected_query_function = r'''@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List available saved queries')
@click.argument('filepath', default='todo.txt', type=click.Path(exists=True))
def query(query, saved, list_queries, filepath):
    """Execute advanced queries against tasks."""
    try:
        config = Config(filepath=filepath)
        saved_query_manager = SavedQueryManager(config.queries_config)
        
        if list_queries:
            available_queries = saved_query_manager.list_queries()
            if not available_queries:
                click.echo("No saved queries found.")
                return
            click.echo("Available saved queries:")
            for name in sorted(available_queries.keys()):
                description = available_queries[name].get('description', 'No description')
                click.echo(f"  - {name}: {description}")
            return

        query_string = ""
        if saved:
            try:
                query_string = saved_query_manager.get_query(saved)
                click.echo(f"Running saved query '{saved}': {query_string}")
            except (KeyError, ValueError):
                click.echo(f"Error: Saved query '{saved}' not found.", err=True)
                sys.exit(1)
        elif query:
            query_string = query
        else:
            click.echo("Error: Please provide a query with --query or a saved query with --saved.", err=True)
            sys.exit(1)

        tasks = get_tasks(todo_filepath=filepath)
        parser = QueryParser()
        executor = QueryExecutor()
        
        ast = parser.parse(query_string)
        results = executor.execute(ast, tasks)
        
        if not results:
            click.echo("No tasks matched the query.")
            return
            
        display = ColorizedDisplay()
        display.display_tasks(results)

    except Exception as e:
        click.echo(f"An unexpected error occurred: {type(e).__name__}: {e}", err=True)
        sys.exit(1)'''

    # This regex will find the whole original query function and replace it
    pattern = re.compile(r'@cli\.command\(\)\s+@click\.option\(\'--query\'.*?def query.*?sys\.exit\(1\)', re.DOTALL)

    if not pattern.search(content):
        print("Error: Could not find the query command function to replace.")
        return False

    new_content = pattern.sub(corrected_query_function, content)
    
    try:
        with open(cli_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully patched {cli_path} with corrected query logic.")
        return True
    except IOError as e:
        print(f"Error writing to {cli_path}: {e}")
        return False

def main():
    cli_file = "src/otm/cli.py"
    if not os.path.exists(cli_file):
        print(f"Fatal: {cli_file} not found.")
        return
        
    success = fix_query_command_logic(cli_file)
    
    if success:
        print("\nRunning tests to verify the fixes...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The test suite has been fully repaired!")
        else:
            print("\n❌ Tests still failed. The improved error message should help identify the final bug.")
    else:
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
