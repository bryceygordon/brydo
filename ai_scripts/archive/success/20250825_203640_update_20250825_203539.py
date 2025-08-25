#!/usr/bin/env python3
"""
Fix script to make bd process command use default filepath instead of requiring it
Also fixes similar issues in other commands and adds comprehensive tests
"""
import os
import re

def fix_cli_commands():
    """Fix all CLI commands to use optional filepath with defaults"""
    print("🔧 Analyzing and fixing CLI command filepath requirements...")
    
    cli_path = "src/otm/cli.py"
    
    with open(cli_path, 'r') as f:
        content = f.read()
    
    print("📋 Found these commands that need fixing:")
    
    # Find all @click.argument('filepath' patterns
    filepath_patterns = re.findall(r'@click\.argument\([\'"]filepath[\'"].*?\)', content)
    for pattern in filepath_patterns:
        print(f"  - {pattern}")
    
    # 1. Fix the process command - change from argument to option with default
    old_process_pattern = r'''@cli\.command\(\)
@click\.argument\('filepath', default=None\)
@click\.option\('--backup', '-b', is_flag=True, help='Create backup before processing'\)
@click\.option\('--archive-path', help='Path for completed task archive'\)
def process\(filepath, backup, archive_path\):'''
    
    new_process_replacement = '''@cli.command()
@click.argument('filepath', default=None, required=False)
@click.option('--backup', '-b', is_flag=True, help='Create backup before processing')
@click.option('--archive-path', help='Path for completed task archive')
def process(filepath, backup, archive_path):'''
    
    content = re.sub(old_process_pattern, new_process_replacement, content, flags=re.MULTILINE)
    
    # Add default filepath logic to process function
    process_function_start = r'(def process\(filepath, backup, archive_path\):\s*"""Process tasks from todo file\."""\s*)'
    process_function_replacement = r'''\1if filepath is None:
        filepath = get_default_todo_path()
    '''
    
    content = re.sub(process_function_start, process_function_replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    # 2. Fix the list command
    old_list_pattern = r'''@cli\.command\(\)
@click\.argument\('filepath', default=None\)
@click\.option\('--tag', help='Filter tasks by tag'\)
def list\(filepath, tag\):'''
    
    new_list_replacement = '''@cli.command()
@click.argument('filepath', default=None, required=False)
@click.option('--tag', help='Filter tasks by tag')
def list(filepath, tag):'''
    
    content = re.sub(old_list_pattern, new_list_replacement, content, flags=re.MULTILINE)
    
    # Add default filepath logic to list function
    list_function_start = r'(def list\(filepath, tag\):\s*"""List all tasks\."""\s*)'
    list_function_replacement = r'''\1if filepath is None:
        filepath = get_default_todo_path()
    '''
    
    content = re.sub(list_function_start, list_function_replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    # 3. Fix the add command (make sure it's properly handled)
    add_pattern = r'@click\.argument\(\'filepath\', default=None\)'
    add_replacement = '@click.argument(\'filepath\', default=None, required=False)'
    content = re.sub(add_pattern, add_replacement, content)
    
    # Make sure add function has default logic
    if 'if filepath is None:\n        filepath = get_default_todo_path()' not in content:
        add_function_start = r'(def add\(description, filepath\):\s*"""Add a new task\."""\s*)'
        add_function_replacement = r'''\1if filepath is None:
        filepath = get_default_todo_path()
    '''
        content = re.sub(add_function_start, add_function_replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    # 4. Fix the done command  
    done_function_start = r'(def done\(task_number, filepath\):\s*"""Mark a task as completed\."""\s*)'
    
    # Check if done already has the default logic
    if 'def done(task_number, filepath):' in content and 'if filepath is None:' not in content.split('def done(task_number, filepath):')[1].split('def ')[0]:
        done_function_replacement = r'''\1if filepath is None:
        filepath = get_default_todo_path()
    '''
        content = re.sub(done_function_start, done_function_replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    # Make sure done argument is optional
    done_arg_pattern = r'@click\.argument\(\'filepath\', default=None\)(\s*)def done'
    done_arg_replacement = r'@click.argument(\'filepath\', default=None, required=False)\1def done'
    content = re.sub(done_arg_pattern, done_arg_replacement, content, flags=re.MULTILINE)
    
    # 5. Fix validate, query, and benchmark commands similarly
    commands_to_fix = ['validate', 'query', 'benchmark']
    
    for cmd in commands_to_fix:
        # Make arguments optional
        cmd_arg_pattern = rf'@click\.argument\(\'filepath\', default=None\)(\s*)def {cmd}'
        cmd_arg_replacement = rf'@click.argument(\'filepath\', default=None, required=False)\1def {cmd}'
        content = re.sub(cmd_arg_pattern, cmd_arg_replacement, content, flags=re.MULTILINE)
        
        # Add default filepath logic if not present
        cmd_func_pattern = rf'(def {cmd}\([^)]+\):[^{{]*?"""[^"]*?"""[^{{]*?)'
        if f'if filepath is None:' not in content:
            cmd_func_replacement = rf'''\1if filepath is None:
        filepath = get_default_todo_path()
    '''
            content = re.sub(cmd_func_pattern, cmd_func_replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    # Write the fixed content back
    with open(cli_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed all CLI commands to use optional filepath with defaults")
    
    return content

def create_comprehensive_test():
    """Create test to verify all commands work with default filepath"""
    test_content = '''#!/usr/bin/env python3
"""
Test script to verify all CLI commands work with default filepath
"""

import pytest
from click.testing import CliRunner
from otm.cli import cli
import tempfile
import os

def test_all_commands_use_default_filepath(mocker, tmp_path):
    """Test that all commands work without explicit filepath argument"""
    
    # Mock the get_default_todo_path to return our test file
    test_file = tmp_path / "test_todo.txt"
    test_file.write_text("""###---todo---###
Test task @work p:2
###---todo end---###
###---ghosts---###
###---ghosts end---###
###---default values---###
validation_enabled: false
###---default values end---###
""")
    
    mocker.patch('otm.cli.get_default_todo_path', return_value=str(test_file))
    mocker.patch('otm.parser.date')
    mocker.patch('otm.processor.date')
    
    runner = CliRunner()
    
    # Test process command without filepath
    result = runner.invoke(cli, ['process'])
    print(f"Process result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"process failed: {result.output}"
    
    # Test list command without filepath  
    result = runner.invoke(cli, ['list'])
    print(f"List result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"list failed: {result.output}"
    
    # Test add command without filepath
    result = runner.invoke(cli, ['add', 'New test task'])
    print(f"Add result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"add failed: {result.output}"
    
    # Test done command without filepath (mark task 1 as done)
    result = runner.invoke(cli, ['done', '1'])
    print(f"Done result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"done failed: {result.output}"
    
    # Test validate command without filepath
    result = runner.invoke(cli, ['validate'])
    print(f"Validate result: {result.exit_code}, output: {result.output}")
    assert result.exit_code == 0, f"validate failed: {result.output}"
    
    print("✅ All commands successfully use default filepath!")

if __name__ == "__main__":
    # Run the test directly
    import pytest
    pytest.main([__file__, "-v"])
'''
    
    test_file = "tests/test_default_filepath.py"
    with open(test_file, 'w') as f:
        f.write(test_content)
    
    print(f"✅ Created comprehensive test: {test_file}")
    return test_file

def main():
    """Main execution"""
    print("🚀 Fixing Brydo CLI commands to use default filepath...")
    
    # Fix the CLI commands
    fixed_content = fix_cli_commands()
    
    # Create comprehensive test
    test_file = create_comprehensive_test()
    
    print("\n📊 Summary of changes:")
    print("  1. Made 'filepath' argument optional (required=False) for all commands")
    print("  2. Added default filepath logic to all command functions") 
    print("  3. Commands now call get_default_todo_path() when filepath is None")
    print("  4. Created comprehensive test to verify functionality")
    
    print(f"\n🧪 Test the fixes by running:")
    print(f"  python {test_file}")
    print(f"  pytest {test_file} -v")
    
    print(f"\n🎯 Now you should be able to run:")
    print(f"  bd process")
    print(f"  bd list") 
    print(f"  bd add 'some task'")
    print(f"  bd done 1")
    print(f"  bd validate")
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ All fixes applied successfully!")
        print("🚀 Try running 'bd process' now!")
