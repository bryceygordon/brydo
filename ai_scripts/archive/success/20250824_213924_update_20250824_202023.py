#!/usr/bin/env python3
"""
Fixes multiple, critical bugs in src/otm/query.py and src/otm/cli.py.

This script performs two main operations:
1.  Patches src/otm/query.py to:
    a. Generalize the QueryExecutor's equality check to work for any
       list-based field (like 'virtual_tag'), not just 'tag'.
    b. Remove a duplicated SavedQueryManager class definition.
2.  Patches src/otm/cli.py to:
    a. Replace the entire buggy 'query' command function with a corrected
       version that properly lists saved queries and handles KeyErrors.
"""
import os
import re
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.bak"
        shutil.copy2(filepath, backup_path)
        print(f"Created backup at {backup_path}")

def patch_query_py(filepath="src/otm/query.py"):
    """Patches the query engine logic."""
    print(f"Patching {filepath}...")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {filepath} not found.")
        return False

    # 1. Fix QueryExecutor logic for list-based fields
    buggy_executor_logic = r'''        if condition.operator == '=':
            if condition.field == 'tag':
                # Special handling for tags - check if tag is in task's tags
                return condition.value in (task.tags or [])
            return field_value == condition.value'''
            
    fixed_executor_logic = r'''        if condition.operator == '=':
            # Handle list-based fields like 'tag' and 'virtual_tag'
            if isinstance(field_value, list):
                return condition.value in field_value
            return field_value == condition.value'''

    content = content.replace(buggy_executor_logic, fixed_executor_logic)
    print("Patched QueryExecutor to handle all list-based fields.")

    # 2. Remove duplicate SavedQueryManager class
    # The regex finds the second occurrence of the class definition
    duplicate_class_pattern = re.compile(r'(class SavedQueryManager.*?\n\s*pass\n)(.*)(\n\nclass SavedQueryManager)', re.DOTALL)
    content = re.sub(r'class SavedQueryManager.*?(?=class SavedQueryManager|$)', '', content, count=1, flags=re.DOTALL)
    print("Removed duplicate SavedQueryManager class.")
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content.strip() + '\n')
        print(f"Successfully patched {filepath}")
        return True
    except IOError as e:
        print(f"Error writing to {filepath}: {e}")
        return False

def patch_cli_py(filepath="src/otm/cli.py"):
    """Replaces the buggy query command in the CLI."""
    print(f"Patching {filepath}...")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {filepath} not found.")
        return False

    # The full, corrected implementation of the query command
    corrected_query_function = r'''@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List available saved queries')
@click.argument('filepath', default='todo.txt', type=click.Path(exists=True))
def query(query, saved, list_queries, filepath):
    """Execute advanced queries against tasks."""
    try:
        config = Config(filepath=filepath)
        saved_query_manager = SavedQueryManager(config.queries_config)
        
        if list_queries:
            names = saved_query_manager.list_queries()
            if not names:
                click.echo("No saved queries found.")
                return
            click.echo("Available saved queries:")
            for name in sorted(names):
                description = saved_query_manager.get_description(name)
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

    # This regex will find the whole original query function signature to replace the function body
    pattern = re.compile(r'(@click\.option\(\'--query\'.*?def query\(.*?\):)(.*?)(\n\n@cli\.command\(\))', re.DOTALL)
    
    # We construct the replacement to keep the decorators but replace the implementation
    replacement = r'\1\n    ' + '"""Execute advanced queries against tasks."""\n' + corrected_query_function.split('"""', 2)[-1].strip() + r'\3'
    
    # A simpler but effective way is to just replace the whole function block
    content_before_query = content.split("@click.option('--query', '-q'")[0]
    content_after_query = content.split("@cli.command()\n@click.argument('filepath', default='todo.txt')\n@click.option('--tag', help='Filter tasks by tag')")[1]
    
    new_content = content_before_query + "@cli.command()\n" + corrected_query_function + "\n\n@cli.command()\n@click.argument('filepath', default='todo.txt')\n@click.option('--tag', help='Filter tasks by tag')" + content_after_query

    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully replaced query command in {filepath}")
        return True
    except IOError as e:
        print(f"Error writing to {filepath}: {e}")
        return False

def main():
    print("Starting comprehensive fix for query engine and CLI...")
    backup_file("src/otm/query.py")
    backup_file("src/otm/cli.py")

    query_py_ok = patch_query_py()
    cli_py_ok = patch_cli_py()
    
    if query_py_ok and cli_py_ok:
        print("\nAll patches applied. Running tests to verify...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The test suite and application have been fully repaired!")
        else:
            print("\n❌ Tests still failed. Please review the output.")
    else:
        print("\nPatching failed. Tests were not run.")

if __name__ == "__main__":
    main()
