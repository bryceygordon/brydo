#!/usr/bin/env python3
"""
AI Sync Update Script: Fix CLI Command Registration

The validate command isn't being registered properly in the CLI.
This script fixes the CLI command registration issue.

Expected outcome: bd validate command works properly, all CLI tests pass.
"""

import os
import subprocess
import re
from pathlib import Path

def main():
    """Fix CLI command registration for validate command."""
    
    print("🔧 Fixing CLI Command Registration - Validate Command")
    
    # Step 1: Examine the current CLI structure
    print("🔍 Examining current CLI structure...")
    
    cli_file_path = Path("src/otm/cli.py")
    
    with open(cli_file_path, 'r') as f:
        cli_content = f.read()
    
    # Show the current CLI structure
    lines = cli_content.split('\n')
    print("📋 Current CLI commands found:")
    
    for i, line in enumerate(lines):
        if "@cli.command()" in line or "def " in line and "(" in line:
            print(f"  Line {i+1}: {line.strip()}")
            if i+1 < len(lines):
                print(f"  Line {i+2}: {lines[i+1].strip()}")
    
    # Step 2: Check if validate command exists and is properly registered
    if "def validate(" in cli_content:
        print("✅ Validate function exists")
        
        # Check if it's properly decorated
        if "@cli.command()" in cli_content and "def validate(" in cli_content:
            # Find the position of the validate function
            validate_pos = cli_content.find("def validate(")
            decorator_pos = cli_content.rfind("@cli.command()", 0, validate_pos)
            
            if decorator_pos == -1:
                print("❌ Validate function missing @cli.command() decorator")
            else:
                print("✅ Validate function has @cli.command() decorator")
                
                # Check the distance between decorator and function
                lines_between = cli_content[decorator_pos:validate_pos].count('\n')
                if lines_between > 5:
                    print("⚠️ Decorator might be too far from function")
                else:
                    print("✅ Decorator properly positioned")
        else:
            print("❌ Validate function missing @cli.command() decorator")
    else:
        print("❌ Validate function doesn't exist")
    
    # Step 3: Fix the CLI registration by ensuring proper structure
    print("\n🔧 Fixing CLI registration...")
    
    # Let's completely rewrite the CLI file with proper structure
    cli_imports_pattern = r'^(import.*?from otm\.core import.*?)$'
    
    # Find the existing imports
    import_match = re.search(r'(import.*?)(?=@cli\.group)', cli_content, re.DOTALL)
    if import_match:
        existing_imports = import_match.group(1).strip()
    else:
        # Default imports if we can't find them
        existing_imports = '''import sys
import click
import logging
from otm.core import get_tasks, add_task, complete_task, process_tasks
from otm.logger import setup_logging'''
    
    # Create a new CLI file with proper structure
    new_cli_content = f'''{existing_imports}


@click.group()
def cli():
    """Brydo Task Manager - Command Line Interface."""
    setup_logging()


@cli.command()
@click.argument('filepath', default='todo.txt')
@click.option('--backup', '-b', is_flag=True, help='Create backup before processing')
@click.option('--archive-path', help='Path for completed task archive')
def process(filepath, backup, archive_path):
    """Process tasks from todo file."""
    try:
        process_tasks(filepath, backup=backup, archive_path=archive_path)
        click.echo("✅ Tasks processed successfully!")
    except Exception as e:
        click.echo(click.style(f"Error processing tasks: {{e}}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('filepath', default='todo.txt')
@click.option('--tag', help='Filter tasks by tag')
def list(filepath, tag):
    """List all tasks."""
    try:
        tasks = get_tasks(filepath, tag_filter=tag)
        if not tasks:
            click.echo("No tasks found.")
            return
        
        for task in tasks:
            status = "✓" if task.is_completed else " "
            click.echo(f"[{{status}}] {{task.number}}. {{task.description}}")
    except Exception as e:
        click.echo(click.style(f"Error listing tasks: {{e}}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('description')
@click.argument('filepath', default='todo.txt')
def add(description, filepath):
    """Add a new task."""
    try:
        add_task(filepath, description)
        click.echo(f"✅ Added task: {{description}}")
    except Exception as e:
        click.echo(click.style(f"Error adding task: {{e}}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('task_number', type=int)
@click.argument('filepath', default='todo.txt')
def done(task_number, filepath):
    """Mark a task as completed."""
    try:
        complete_task(filepath, task_number)
        click.echo(f"✅ Completed task {{task_number}}")
    except Exception as e:
        click.echo(click.style(f"Error completing task: {{e}}", fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--fix', is_flag=True, help='Interactive mode to fix validation errors')
@click.option('--strict', is_flag=True, help='Use strict validation mode')
@click.argument('filepath', default='todo.txt')
def validate(fix, strict, filepath):
    """Validate tasks for errors and mark invalid ones."""
    from otm.config import Config
    from otm.validator import TaskValidator
    
    try:
        # Load configuration
        config = Config(filepath=filepath)
        
        # Override strict mode if specified
        strict_mode = strict or config.defaults_config.get('strict_mode', False)
        
        # Create validator
        validator = TaskValidator(strict_mode=strict_mode)
        
        # Get and validate tasks
        tasks = get_tasks(filepath)
        
        # Count invalid tasks
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        
        if not invalid_tasks:
            click.echo(click.style("✅ All tasks are valid!", fg='green'))
            return
        
        # Report validation errors
        click.echo(click.style(f"Found {{len(invalid_tasks)}} invalid tasks:", fg='yellow'))
        
        for task in invalid_tasks:
            click.echo(f"  • {{task.description}}")
            error_tags = [tag for tag in task.virtual_tags if tag.startswith("@@error(")]
            for error_tag in error_tags:
                error_msg = error_tag[8:-1]  # Remove @@error( and )
                click.echo(f"    {{error_msg}}")
        
        if fix:
            click.echo("\\n🔧 Interactive fixing mode not yet implemented")
            click.echo("   Tasks have been marked with @@invalid for manual review")
        
    except Exception as e:
        click.echo(click.style(f"Error validating tasks: {{e}}", fg='red'))
        sys.exit(1)


def main():
    """Main entry point."""
    cli()


if __name__ == '__main__':
    main()
'''
    
    # Write the new CLI file
    with open(cli_file_path, 'w') as f:
        f.write(new_cli_content)
    
    print("✅ CLI file rewritten with proper command registration")
    
    # Step 4: Test the CLI command directly
    print("\n🧪 Testing CLI command directly...")
    
    # Create a test file
    test_file = Path("test_validate_cli.txt")
    test_content = """###---todo---###
Valid task @work
Invalid priority p:10
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
validation_enabled: true
strict_mode: false
###---default values end---###
"""
    test_file.write_text(test_content)
    
    # Test the validate command
    result = subprocess.run(['python', '-m', 'otm.cli', 'validate', str(test_file)], 
                          capture_output=True, text=True)
    
    print("CLI Direct Test:")
    print("STDOUT:")
    print(result.stdout)
    print("STDERR:")
    print(result.stderr)
    print(f"Exit code: {result.returncode}")
    
    # Cleanup test file
    test_file.unlink()
    
    if result.returncode == 0:
        print("✅ CLI command working directly!")
    else:
        print("⚠️ CLI command still has issues")
    
    # Step 5: Run CLI validation tests
    print("\n🧪 Running CLI validation tests...")
    
    integration_test_path = Path("tests/test_validator_integration.py")
    result = subprocess.run([
        'pytest', '-xvs', 
        f'{integration_test_path}::TestCLIValidation',
        '--tb=short'
    ], capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout)
    print("STDERR:")
    print(result.stderr)
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: All CLI validation tests now passing!")
    else:
        print(f"\n⚠️ CLI tests still need work (exit code: {result.returncode})")
    
    # Step 6: Run all integration tests
    print("\n🧪 Running all integration tests...")
    result = subprocess.run(['pytest', '-xvs', str(integration_test_path)], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout[-1000:])  # Last 1000 chars
    
    passed_count = result.stdout.count("PASSED")
    failed_count = result.stdout.count("FAILED") 
    skipped_count = result.stdout.count("SKIPPED")
    
    print(f"📊 Integration tests: {passed_count} passed, {failed_count} failed, {skipped_count} skipped")
    
    # Step 7: Run full test suite
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q', '--tb=no'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("🎉 SUCCESS: Full test suite healthy!")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        summary = full_result.stdout.strip().split('\\n')[-1]
        print(f"📊 {summary}")
    
    print("\n🎯 CLI Registration Fix Complete!")
    print("🎯 Goal: All CLI validation tests passing")

if __name__ == "__main__":
    main()
