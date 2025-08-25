#!/usr/bin/env python3
"""
Fix the CLI syntax error caused by the previous update.
"""

import os
import shutil
from datetime import datetime

def main():
    """Fix CLI syntax error."""
    
    print("🔧 Fixing CLI syntax error...")
    
    cli_path = "src/otm/cli.py"
    
    # Restore from backup and try a cleaner approach
    backups = [f for f in os.listdir("src/otm/") if f.startswith("cli.py.backup_")]
    if backups:
        latest_backup = sorted(backups)[-1]
        backup_path = f"src/otm/{latest_backup}"
        
        print(f"🔄 Restoring from backup: {backup_path}")
        shutil.copy2(backup_path, cli_path)
        
        # Now make minimal, safe changes
        with open(cli_path, 'r') as f:
            content = f.read()
        
        print("✅ Restored CLI from backup")
        
        # Make minimal changes
        # 1. Add import
        if "from otm.brydo_config import get_brydo_config" not in content:
            logger_import = "from otm.logger import setup_logging"
            content = content.replace(
                logger_import,
                logger_import + "\nfrom otm.brydo_config import get_brydo_config"
            )
        
        # 2. Add helper function before @cli.group()
        helper_func = '''
def get_default_todo_path():
    """Get the default todo.txt path from configuration."""
    brydo_config = get_brydo_config()
    return brydo_config.get_todo_path()

'''
        
        cli_group_pos = content.find("@click.group()")
        if cli_group_pos != -1 and "def get_default_todo_path():" not in content:
            content = content[:cli_group_pos] + helper_func + content[cli_group_pos:]
        
        # 3. Just update the process command for now (safest)
        # Replace: @click.argument('filepath', default='todo.txt')
        # With:    @click.argument('filepath', default=None)
        content = content.replace(
            "@click.argument('filepath', default='todo.txt')",
            "@click.argument('filepath', default=None)"
        )
        
        # 4. Add filepath defaulting only to process command
        process_func = 'def process(filepath, backup, archive_path):'
        process_pos = content.find(process_func)
        
        if process_pos != -1:
            # Find the docstring end
            docstring_start = content.find('"""', process_pos)
            if docstring_start != -1:
                docstring_end = content.find('"""', docstring_start + 3) + 3
                next_line = content.find('\n', docstring_end) + 1
                
                # Insert filepath defaulting
                filepath_logic = "    if filepath is None:\n        filepath = get_default_todo_path()\n    "
                content = content[:next_line] + filepath_logic + content[next_line:]
        
        # Write the corrected CLI
        with open(cli_path, 'w') as f:
            f.write(content)
        
        print("✅ Applied minimal, safe CLI updates")
        
        # Test syntax
        try:
            import ast
            with open(cli_path, 'r') as f:
                ast.parse(f.read())
            print("✅ CLI syntax is valid")
        except SyntaxError as e:
            print(f"❌ Still has syntax error: {e}")
            return False
        
    else:
        print("❌ No backup found to restore from")
        return False
    
    print("\n🚀 Now try:")
    print("pipx install . --force")
    print("bd --help")
    
    return True

if __name__ == "__main__":
    main()
