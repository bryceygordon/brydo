#!/usr/bin/env python3
"""
Fixes tests/test_cli.py by adding the missing 'init' command to src/otm/cli.py.

The previous script fixed the syntax and imports, but revealed that the 'init'
command, which the tests rely on, was completely missing. This script
re-implements the 'init' command, which creates a default todo.txt file.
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

def add_init_command(cli_path="src/otm/cli.py"):
    """
    Adds the init command to the CLI file.
    """
    print(f"Attempting to add 'init' command to {cli_path}...")
    backup_file(cli_path)

    try:
        with open(cli_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {cli_path} not found.")
        return False

    init_command_code = r'''
@cli.command()
@click.option('--path', default='~/todo.txt', help='Path to create the todo file.')
def init(path):
    """Initializes the Brydo environment by creating a todo.txt file."""
    filepath = os.path.expanduser(path)
    if os.path.exists(filepath):
        click.echo(f"File already exists at {filepath}")
        return

    default_content = """###---todo---###
###---todo end---###
###---ghosts---###
###---ghosts end---###
###---no---###
###---no end---###
###---constructors---###
###---constructors end---###
###---tags---###
###---tags end---###
###---alias---###
###---alias end---###
###---default values---###
###---default values end---###
###---queries---###
###---queries end---###
"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(default_content)
        click.echo(f"✅ Created default todo file at {filepath}")
    except IOError as e:
        click.echo(click.style(f"Error creating file: {e}", fg='red'), err=True)
        sys.exit(1)
'''

    # Find the end of the main cli() function to insert the new command after it
    insertion_point_pattern = re.compile(r'(def cli\(\):.*?setup_logging\(\))', re.DOTALL)
    
    if insertion_point_pattern.search(content):
        content = insertion_point_pattern.sub(r'\1' + '\n' + init_command_code, content, count=1)
        print("Successfully inserted 'init' command.")
    else:
        print("Error: Could not find the main cli() function to insert the command after.")
        return False

    try:
        with open(cli_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Successfully patched {cli_path}")
        return True
    except IOError as e:
        print(f"Error writing to {cli_path}: {e}")
        return False

def main():
    cli_file = "src/otm/cli.py"
    if not os.path.exists(cli_file):
        print(f"Fatal: {cli_file} not found.")
        return
        
    success = add_init_command(cli_file)
    
    if success:
        print("\nRunning tests to verify the final fix...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n✅ All tests passed! The test suite has been successfully repaired.")
        else:
            print("\n❌ Tests failed. Please review the output above.")
    else:
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
