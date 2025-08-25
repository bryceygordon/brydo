#!/usr/bin/env python3
"""
Complete fix for directory persistence - apply to ALL commands properly.
"""

import os
import shutil
from datetime import datetime

def main():
    """Apply complete directory persistence fix."""
    
    print("🔧 Applying complete directory persistence fix...")
    
    cli_path = "src/otm/cli.py"
    
    # Read current CLI
    with open(cli_path, 'r') as f:
        content = f.read()
    
    # Create backup
    backup_path = f"{cli_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(cli_path, backup_path)
    print(f"✅ Created backup: {backup_path}")
    
    # 1. Make sure helper function exists and is correct
    if "def get_default_todo_path():" not in content:
        helper_func = '''
def get_default_todo_path():
    """Get the default todo.txt path from configuration."""
    brydo_config = get_brydo_config()
    return brydo_config.get_todo_path()

'''
        # Insert before @cli.group()
        cli_group_pos = content.find("@click.group()")
        content = content[:cli_group_pos] + helper_func + content[cli_group_pos:]
    
    # 2. Fix init command to be properly interactive
    # Find the current init command
    init_start = content.find("@cli.command()\n@click.option('--path'")
    init_end = content.find('\n\n@cli.command()', init_start)
    if init_end == -1:
        # Look for next function definition
        next_def = content.find('\ndef ', init_start + 100)  # Skip current def
        if next_def != -1:
            init_end = content.rfind('\n\n', init_start, next_def)
        else:
            init_end = content.find('\n\ndef main():', init_start)
    
    if init_start != -1 and init_end != -1:
        new_init_command = '''@cli.command()
@click.option('--path', help='Path to create the todo file (optional)')
def init(path):
    """Initializes the Brydo environment by creating a todo.txt file."""
    brydo_config = get_brydo_config()
    
    if path:
        # Path provided via command line
        todo_path = os.path.expanduser(path)
        directory = os.path.dirname(todo_path) or os.getcwd()
        brydo_config.set_directory(directory)
        todo_path = brydo_config.get_todo_path()
    else:
        # Interactive mode - ask user where to put files
        current_dir = brydo_config.get_directory()
        click.echo(f"📁 Where would you like to store your Brydo files?")
        click.echo(f"   Current default: {current_dir}")
        click.echo(f"   Press Enter to use default, or type a new path:")
        
        user_input = input("📂 Directory: ").strip()
        
        if user_input:
            directory = os.path.expanduser(user_input)
            brydo_config.set_directory(directory)
        
        todo_path = brydo_config.get_todo_path()
        
        click.echo(f"✅ Brydo will use directory: {brydo_config.get_directory()}")
        click.echo(f"📄 Todo file: {todo_path}")

    if os.path.exists(todo_path):
        click.echo(f"File already exists at {todo_path}")
        return

    # Ensure directory exists
    os.makedirs(os.path.dirname(todo_path) or os.getcwd(), exist_ok=True)

    default_content = f\"\"\"###---todo---###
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
validation_enabled: true
strict_mode: false
archive_path: {brydo_config.get_done_path()}
postpone: 7d
expose_virtual_tags: false
###---default values end---###
###---queries---###
###---queries end---###
###---colors---###
###---colors end---###
\"\"\"

    try:
        with open(todo_path, 'w', encoding='utf-8') as f:
            f.write(default_content)
        click.echo(f"✅ Created todo file at {todo_path}")
        click.echo(f"🎯 All future Brydo commands will use this directory by default")
    except IOError as e:
        click.echo(click.style(f"Error creating file: {e}", fg='red'), err=True)
        sys.exit(1)'''
        
        content = content[:init_start] + new_init_command + content[init_end:]
        print("✅ Updated init command to be interactive")
    
    # 3. Update ALL command arguments to use default=None
    commands_to_fix = [
        ("@click.argument('filepath', default='todo.txt')", "@click.argument('filepath', default=None)"),
        ("@click.argument('filepath', default=None)", "@click.argument('filepath', default=None)")  # Keep existing
    ]
    
    for old, new in commands_to_fix:
        if old in content:
            content = content.replace(old, new)
            print(f"✅ Updated filepath argument: {old}")
    
    # 4. Add filepath defaulting logic to ALL commands that need it
    commands_needing_filepath = ['process', 'list', 'add', 'done', 'query', 'validate', 'benchmark']
    
    for cmd in commands_needing_filepath:
        # Look for the function definition
        func_pattern = f"def {cmd}("
        func_start = content.find(func_pattern)
        
        if func_start != -1:
            # Find the docstring
            docstring_start = content.find('"""', func_start)
            docstring_end = content.find('"""', docstring_start + 3)
            
            if docstring_start != -1 and docstring_end != -1:
                # Insert after docstring
                insert_pos = content.find('\n', docstring_end) + 1
                
                # Check if filepath defaulting already exists
                check_area = content[insert_pos:insert_pos + 200]
                if "if filepath is None:" not in check_area:
                    filepath_logic = "    if filepath is None:\n        filepath = get_default_todo_path()\n    "
                    content = content[:insert_pos] + filepath_logic + content[insert_pos:]
                    print(f"✅ Added filepath defaulting to {cmd} command")
    
    # 5. Make sure import exists
    if "from otm.brydo_config import get_brydo_config" not in content:
        logger_import = "from otm.logger import setup_logging"
        content = content.replace(
            logger_import,
            logger_import + "\nfrom otm.brydo_config import get_brydo_config"
        )
        print("✅ Added brydo_config import")
    
    # Write the updated CLI
    with open(cli_path, 'w') as f:
        f.write(content)
    
    # Test syntax
    try:
        import ast
        ast.parse(content)
        print("✅ CLI syntax is valid")
    except SyntaxError as e:
        print(f"❌ Syntax error: {e}")
        return False
    
    print("\n🚀 Now for proper reinstallation:")
    print("1. pipx uninstall brydo")
    print("2. pipx install .")
    print("3. bd init  # Should ask where to put files")
    print("4. bd add 'test task'  # Should work without filepath")
    print("5. bd process  # Should work from any directory")
    
    return True

if __name__ == "__main__":
    main()
