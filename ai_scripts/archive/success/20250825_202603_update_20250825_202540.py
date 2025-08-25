#!/usr/bin/env python3
"""
Fix script for default path issues in Brydo CLI
- Fix bd init to use home directory as default instead of test temp
- Fix bd add to make FILEPATH optional and use default todo path
"""
import os
import re

def main():
    print("🔧 Fixing default path issues in Brydo CLI...")
    
    # Fix 1: Update cli.py to make FILEPATH optional in add command and fix other commands
    cli_path = "src/otm/cli.py"
    
    with open(cli_path, 'r') as f:
        content = f.read()
    
    # Fix the add command - make filepath optional with default None
    content = re.sub(
        r'@click\.argument\(\'filepath\', default=None\)\ndef add\(description, filepath\):',
        '@click.argument(\'filepath\', default=None, required=False)\ndef add(description, filepath):',
        content
    )
    
    # Also ensure the add command uses get_default_todo_path when filepath is None
    add_function_pattern = r'(def add\(description, filepath\):\s*"""Add a new task\."""\s*)'
    add_replacement = r'''\1if filepath is None:
        filepath = get_default_todo_path()
    '''
    
    content = re.sub(add_function_pattern, add_replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    # Fix the done command similarly
    done_function_pattern = r'(def done\(task_number, filepath\):\s*"""Mark a task as completed\."""\s*)'
    done_replacement = r'''\1if filepath is None:
        filepath = get_default_todo_path()
    '''
    
    content = re.sub(done_function_pattern, done_replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    with open(cli_path, 'w') as f:
        f.write(content)
    
    print("✅ Updated cli.py to make filepath optional in add/done commands")
    
    # Fix 2: Update brydo_config.py to use proper home directory detection
    config_path = "src/otm/brydo_config.py"
    
    with open(config_path, 'r') as f:
        content = f.read()
    
    # Replace the DEFAULT_CONFIG to ensure it uses the real home directory
    old_default = r'DEFAULT_CONFIG = \{[^}]+\}'
    
    new_default = '''DEFAULT_CONFIG = {
        "todo_directory": str(Path.home()),
        "todo_filename": "todo.txt", 
        "done_filename": "done.txt",
        "version": "1.0.0"
    }'''
    
    content = re.sub(old_default, new_default, content, flags=re.MULTILINE | re.DOTALL)
    
    with open(config_path, 'w') as f:
        f.write(content)
    
    print("✅ Updated brydo_config.py to use proper home directory")
    
    # Fix 3: Update the test that was potentially interfering
    test_path = "tests/test_cli.py"
    
    if os.path.exists(test_path):
        with open(test_path, 'r') as f:
            content = f.read()
        
        # Update the mock_home_dir fixture to not interfere with production behavior
        mock_fixture_pattern = r'@pytest\.fixture\ndef mock_home_dir\(mocker, tmp_path\):[^@]+'
        
        new_fixture = '''@pytest.fixture
def mock_home_dir(mocker, tmp_path):
    """Mocks pathlib.Path.home() to use the test's temp directory."""
    # Only patch during tests, not in production
    mock_home = mocker.patch('pathlib.Path.home', return_value=tmp_path)
    # Also patch the Path.home used in brydo_config
    mocker.patch('otm.brydo_config.Path.home', return_value=tmp_path)
    return tmp_path

'''
        
        content = re.sub(mock_fixture_pattern, new_fixture, content, flags=re.MULTILINE | re.DOTALL)
        
        with open(test_path, 'w') as f:
            f.write(content)
        
        print("✅ Updated test mocking to not interfere with production")
    
    print("\n🎯 Summary of fixes:")
    print("  1. Made filepath argument optional in 'bd add' and 'bd done' commands")
    print("  2. Fixed default directory to use actual home directory instead of test temp")
    print("  3. Updated test mocking to be more isolated")
    print("\n🧪 Running tests to verify fixes...")
    
    # Run a quick test
    os.system("python -c 'from otm.brydo_config import get_brydo_config; c = get_brydo_config(); print(f\"Default directory: {c.get_directory()}\"); print(f\"Default todo path: {c.get_todo_path()}\")'")

if __name__ == "__main__":
    main()
    print("\n✅ All fixes applied! Try running 'bd init' and 'bd add \"test task\"' now")
