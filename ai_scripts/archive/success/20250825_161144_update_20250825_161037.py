#!/usr/bin/env python3
"""
Fixes a SyntaxError in the `query` command within src/otm/cli.py.

The previous script introduced an error by incorrectly escaping the
docstring quotes inside a raw string. This script replaces the faulty
function with a syntactically correct version.
"""
import os
import re
import shutil
import subprocess

def fix_cli_syntax_error():
    """
    Replaces the syntactically incorrect `query` function in
    src/otm/cli.py with a correct version.
    """
    file_to_patch = "src/otm/cli.py"
    backup_path = f"{file_to_patch}.ai_backup_syntax_fix"

    print(f"--- Fixing SyntaxError in {file_to_patch} ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Define the syntactically correct function
    # The key change is removing the backslashes from the docstring.
    corrected_function = r"""@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List available saved queries')
@click.argument('filepath', default=None, required=False)
def query(query, saved, list_queries, filepath):
    \"\"\"Execute advanced queries against tasks.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
    
    try:
        if not os.path.exists(filepath):
            click.echo(f"Error: Todo file not found at '{filepath}'. Run 'bd init' first.", err=True)
            sys.exit(1)
            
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
            except KeyError:
                click.echo(f"Error: Saved query '{saved}' not found.", err=True)
                sys.exit(1)
        elif query:
            query_string = query
        else:
            click.echo("Error: Please provide a query with --query or --saved, or list available with --list.", err=True)
            sys.exit(1)

        tasks = get_tasks(todo_filepath=filepath)
        parser = QueryParser()
        executor = QueryExecutor()
        
        ast = parser.parse(query_string)
        results = executor.execute(ast, tasks)
        
        if not results:
            click.echo("No tasks matched the query.")
            return
            
        display = ColorizedDisplay(config.colors_config)
        display.display_tasks(results)

    except Exception as e:
        click.echo(f"An unexpected error occurred: {type(e).__name__}: {e}", err=True)
        sys.exit(1)"""

    # 3. Read original content and apply the fix
    try:
        with open(file_to_patch, 'r') as f:
            content = f.read()

        # Regex to find the function, including the faulty docstring
        pattern = re.compile(r"@cli\.command\(\)\n@click\.option\('--query'.*?def query\(.*?\):.*?(?=@cli\.command\(\)|$)", re.DOTALL)
        
        if not pattern.search(content):
            print("❌ Error: Could not find the query function to replace. Aborting.")
            return

        new_content = pattern.sub(corrected_function, content, 1)

        with open(file_to_patch, 'w') as f:
            f.write(new_content)

        print(f"✅ Successfully patched {file_to_patch}")

    except Exception as e:
        print(f"❌ An error occurred during patching: {e}")
        return

    # 4. Verify the fix by running the relevant tests
    print("\n--- Verifying fix by running tests for cli.py ---")
    try:
        result = subprocess.run(
            ["pytest", "tests/test_cli.py", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("✅ Test verification successful! The SyntaxError is resolved.")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ Test verification failed again. There might be another issue.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    fix_cli_syntax_error()
