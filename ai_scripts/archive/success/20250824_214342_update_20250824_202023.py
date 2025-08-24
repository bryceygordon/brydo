#!/usr/bin/env python3
"""
DIAGNOSTIC SCRIPT: Exposes the hidden exception in the query command.

This script modifies the final 'except' block in the 'query' command within
src/otm/cli.py. Instead of silently exiting with code 1, it will now re-raise
the exception that is being caught.

This will cause the test to fail with a full traceback, revealing the true
root cause of the problem.
"""
import os
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.bak"
        shutil.copy2(filepath, backup_path)
        print(f"Created backup at {backup_path}")

def expose_hidden_exception(cli_path="src/otm/cli.py"):
    """
    Modifies the query command's exception handler to re-raise errors.
    """
    print(f"Applying diagnostic patch to {cli_path}...")
    backup_file(cli_path)

    try:
        with open(cli_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {cli_path} not found.")
        return False

    # The original, silent exception block
    original_block = r'''    except Exception as e:
        click.echo(f"An unexpected error occurred: {type(e).__name__}: {e}", err=True)
        sys.exit(1)'''
    
    # The new block that will show us the full traceback
    diagnostic_block = r'''    except Exception as e:
        click.echo(f"DIAGNOSTIC: Re-raising caught exception to expose root cause.", err=True)
        raise'''

    if original_block not in content:
        print("Error: Could not find the exception block to modify.")
        if diagnostic_block in content:
            print("Diagnostic patch seems to be already applied.")
            return True
        return False

    new_content = content.replace(original_block, diagnostic_block)

    try:
        with open(cli_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully applied diagnostic patch.")
        return True
    except IOError as e:
        print(f"Error writing to {cli_path}: {e}")
        return False

def main():
    cli_file = "src/otm/cli.py"
    if not os.path.exists(cli_file):
        print(f"Fatal: {cli_file} not found.")
        return
        
    success = expose_hidden_exception(cli_file)
    
    if success:
        print("\nRunning tests. Expecting a new failure with a full traceback...")
        os.system("pytest -xvs")
        print("\n---")
        print("Please provide the new test output. The traceback will show us the real bug.")
        print("---")

    else:
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
