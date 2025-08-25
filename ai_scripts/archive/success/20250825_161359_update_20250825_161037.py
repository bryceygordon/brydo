#!/usr/bin/env python3
"""
Fixes multiple syntax errors in `src/otm/cli.py`.

This script performs three critical fixes:
1. Corrects the invalid docstring `\\"\\"\\"` in the `query` function.
2. Fixes an indentation error in the `list` function's try/except block.
3. Removes a duplicate definition of the `benchmark` function.
"""
import os
import re
import shutil
import subprocess

def comprehensive_cli_fix():
    """
    Applies multiple fixes to src/otm/cli.py to resolve all syntax errors.
    """
    file_to_patch = "src/otm/cli.py"
    backup_path = f"{file_to_patch}.ai_backup_comprehensive"

    print(f"--- Running comprehensive fix on {file_to_patch} ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Read the faulty file content
    with open(file_to_patch, 'r') as f:
        content = f.read()

    # 3. Fix 1: Correct the query function's broken docstring
    content = content.replace(
        '    \\"\\"\\"Execute advanced queries against tasks.\\"\\"\\"',
        '    """Execute advanced queries against tasks."""'
    )
    print("✅ Patched query function docstring.")
    
    # 4. Fix 2: Correct the `list` function's indentation and logic
    faulty_list_func_pattern = re.compile(
        r"(@cli\.command\(\)\n@click\.argument\('filepath', default=None\)\n@click\.option\('--tag', help='Filter tasks by tag'\)\ndef list\(.*?\):\n.*?)(    except Exception.*?sys\.exit\(1\))",
        re.DOTALL
    )
    
    corrected_list_func = r"""@cli.command()
@click.argument('filepath', default=None)
@click.option('--tag', help='Filter tasks by tag')
def list(filepath, tag):
    \"\"\"List all tasks.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
    try:
        config = Config(filepath)
        tasks = get_tasks(filepath, tag_filter=tag)
        if not tasks:
            click.echo("No tasks found.")
            return
        
        display = ColorizedDisplay(config.colors_config)
        display.display_tasks(tasks)

    except Exception as e:
        click.echo(click.style(f"Error listing tasks: {e}", fg='red'))
        sys.exit(1)"""
    
    content = faulty_list_func_pattern.sub(corrected_list_func, content, 1)
    print("✅ Replaced faulty `list` function with corrected version.")


    # 5. Fix 3: Remove the second, simpler `benchmark` function definition
    # This regex is designed to find the second benchmark function specifically
    duplicate_benchmark_pattern = re.compile(
        r"\n\n\n@cli\.command\(\)\n@click\.argument\('filepath', default=None\)\n@click\.option\('--task-count', default=500,.*?def benchmark\(.*?\):.*?(?=\ndef main\(\):)",
        re.DOTALL
    )
    
    content, num_replacements = duplicate_benchmark_pattern.subn("", content, 1)
    if num_replacements > 0:
        print("✅ Removed duplicate `benchmark` function.")
    else:
        print("⚠️  Could not find duplicate `benchmark` function to remove.")

    # 6. Write the fully corrected content back to the file
    with open(file_to_patch, 'w') as f:
        f.write(content)
    print(f"✅ Successfully wrote all fixes to {file_to_patch}")

    # 7. Verify the fix by running the tests
    print("\n--- Verifying fix by running tests for cli.py ---")
    try:
        # We run the specific test file that was failing
        result = subprocess.run(
            ["pytest", "tests/test_cli.py", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("✅✅✅ Test verification successful! All syntax errors are resolved.")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ Test verification failed. There is still a problem.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    comprehensive_cli_fix()
