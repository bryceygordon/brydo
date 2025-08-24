#!/usr/bin/env python3
"""
AI Sync Update Script: Examine Parser API and Fix CLI

The Parser class doesn't have the expected methods. This script examines the existing
Parser API and uses the correct method to load tasks for the CLI query command.

Expected outcome: CLI should use the correct task loading approach.
"""

import os
import subprocess
from pathlib import Path

def main():
    """Examine Parser API and fix CLI command."""
    
    print("🔧 Examining Parser API and Fixing CLI Command")
    
    # First, let's examine the Parser class to understand its API
    parser_file_path = Path("src/otm/parser.py")
    
    if parser_file_path.exists():
        print("📝 Examining Parser class...")
        with open(parser_file_path, 'r') as f:
            parser_content = f.read()
        
        # Look for method definitions
        methods = []
        for line in parser_content.split('\n'):
            if 'def ' in line and 'self' in line:
                method_name = line.strip().split('def ')[1].split('(')[0]
                methods.append(method_name)
        
        print(f"📋 Found Parser methods: {methods}")
    
    # Also check core.py to see how tasks are loaded elsewhere
    core_file_path = Path("src/otm/core.py")
    if core_file_path.exists():
        print("📝 Examining core.py for task loading patterns...")
        with open(core_file_path, 'r') as f:
            core_content = f.read()
        
        # Look for how tasks are loaded/parsed
        if "process_tasks" in core_content:
            print("✅ Found process_tasks function in core.py")
        
        # Look for Parser usage patterns
        parser_usage_lines = [line.strip() for line in core_content.split('\n') if 'parser' in line.lower()]
        print(f"📋 Parser usage patterns in core.py: {parser_usage_lines[:3]}...")
    
    # Now let's fix the CLI command with the simplest approach
    # Use core.process_tasks which should return processed Task objects
    print("📝 Updating CLI command to use core.process_tasks...")
    
    cli_file_path = Path("src/otm/cli.py")
    
    with open(cli_file_path, 'r') as f:
        cli_content = f.read()
    
    # Find the query command function and replace the task loading part
    # Look for the part that loads tasks
    
    # Replace the entire task loading section with a simple approach
    old_task_loading = '''        # Load configuration and tasks
        config = Config()
        parser = Parser()
        
        # Parse the raw task lines
        tasks = []
        if config.tasks_raw:
            parsed_tasks = parser.parse(config.tasks_raw, is_ghost=False)
            tasks.extend(parsed_tasks)'''
    
    new_task_loading = '''        # Load and process tasks using core functionality
        from otm.core import process_tasks
        tasks = process_tasks('todo.txt', backup=False)'''
    
    cli_content = cli_content.replace(old_task_loading, new_task_loading)
    
    # Also need to handle the config loading for saved queries
    # Keep the config loading but separate from task loading
    
    # If that didn't work, try a different pattern
    if old_task_loading not in cli_content:
        print("🔄 Pattern not found, trying different replacement...")
        
        # Look for the start of the query function and replace the whole loading section
        import re
        
        # Find the query function
        query_function_pattern = r'def query\(.*?\):(.*?)try:(.*?)# Load.*?config = Config\(\)(.*?)except'
        
        replacement = '''def query(query, saved, list_queries):
    """Execute advanced queries against tasks."""
    
    try:
        # Load and process tasks
        from otm.core import process_tasks
        from otm.config import Config
        
        config = Config()
        tasks = process_tasks('todo.txt', backup=False)
        
    except'''
        
        cli_content = re.sub(query_function_pattern, replacement, cli_content, flags=re.DOTALL)
    
    with open(cli_file_path, 'w') as f:
        f.write(cli_content)
    
    print("✅ CLI command updated")
    
    # Test a single CLI integration test first
    print("\n🧪 Testing single CLI integration test...")
    result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_direct_query'], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout[-1000:])  # Last 1000 chars
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: CLI integration test is working!")
        
        # Run all CLI tests
        print("\n🧪 Running all CLI integration tests...")
        all_cli_result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration'], 
                                      capture_output=True, text=True)
        
        if all_cli_result.returncode == 0:
            print("✅ All CLI integration tests pass!")
        else:
            print(f"⚠️  Some CLI tests still failing ({all_cli_result.returncode})")
    else:
        print(f"\n⚠️  Test still failing (exit code: {result.returncode})")
        
        # Let's examine the exact error
        if "Error:" in result.stdout:
            error_line = [line for line in result.stdout.split('\n') if line.strip().startswith('Error:')][0]
            print(f"🐛 Error: {error_line}")
        
        # Try one more approach - maybe we need to import differently
        print("🔧 Trying final approach with direct task creation...")
        
        final_approach = '''        # Load configuration 
        config = Config()
        
        # Create tasks from config data
        from otm.task import Task
        tasks = []
        for line in config.tasks_raw:
            if line.strip():  # Skip empty lines
                task = Task(raw_line=line)
                tasks.append(task)'''
        
        # Replace the task loading one more time
        cli_content = cli_content.replace(new_task_loading, final_approach)
        
        with open(cli_file_path, 'w') as f:
            f.write(cli_content)
        
        print("📝 Applied final approach - testing...")
        
        final_result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_direct_query'], 
                                    capture_output=True, text=True)
        
        if final_result.returncode == 0:
            print("✅ Final approach works!")
        else:
            print("⚠️  Still having issues - may need manual debugging")
    
    # Check overall test health
    print("\n🧪 Checking overall test suite health...")
    health_result = subprocess.run(['pytest', 'tests/', '-x', '--tb=no', '-q'], 
                                 capture_output=True, text=True)
    
    if health_result.returncode == 0:
        print("✅ Test suite is healthy")
        print(f"📊 {health_result.stdout.strip()}")
    else:
        print("⚠️  Test suite has issues")
        summary_lines = [line for line in health_result.stdout.split('\n') if 'failed' in line or 'passed' in line]
        for line in summary_lines:
            print(f"  {line}")

if __name__ == "__main__":
    main()
