#!/usr/bin/env python3
"""
AI Sync Update Script: Fix CLI with Correct Parser API

Now I can see the actual Parser API. The Parser has parse_lines() method and 
core.py has a get_tasks() function that does exactly what I need.

Expected outcome: CLI integration tests should pass.
"""

import os
import subprocess
from pathlib import Path

def main():
    """Fix the CLI command to use the correct API."""
    
    print("🔧 Fixing CLI Command with Correct Parser API")
    print("✅ Found Parser.parse_lines() method")
    print("✅ Found core.get_tasks() function")
    
    # Update the CLI command to use the correct approach
    cli_file_path = Path("src/otm/cli.py")
    
    with open(cli_file_path, 'r') as f:
        cli_content = f.read()
    
    print("📝 Updating CLI query command with correct task loading...")
    
    # Find the query function and replace the task loading section completely
    # Look for the problematic section and replace it with the simple get_tasks call
    
    # The correct approach is to use get_tasks() from core.py
    correct_task_loading = '''        # Load and process tasks using the existing get_tasks function
        from otm.core import get_tasks
        
        # Get tasks from the todo.txt file in current directory
        tasks = get_tasks('todo.txt')'''
    
    # Replace any existing task loading logic in the query function
    import re
    
    # Find the query function
    query_func_start = cli_content.find('def query(')
    if query_func_start == -1:
        print("❌ Could not find query function")
        return
    
    # Find the try block in the query function
    try_start = cli_content.find('try:', query_func_start)
    if try_start == -1:
        print("❌ Could not find try block in query function")
        return
    
    # Find the end of the task loading section (look for the --list flag handling)
    list_flag_start = cli_content.find('# Handle --list flag', try_start)
    if list_flag_start == -1:
        print("❌ Could not find list flag section")
        return
    
    # Replace everything between try: and # Handle --list flag
    before_try = cli_content[:try_start + 4]  # Include 'try:'
    after_task_loading = cli_content[list_flag_start:]
    
    # Construct the new query function with correct task loading
    new_cli_content = before_try + '''
        ''' + correct_task_loading + '''
        
        ''' + after_task_loading
    
    with open(cli_file_path, 'w') as f:
        f.write(new_cli_content)
    
    print("✅ CLI command updated with correct task loading")
    
    # Test the CLI integration
    print("\n🧪 Testing CLI integration...")
    result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_direct_query'], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout[-1500:])  # Last 1500 chars
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: CLI integration test passes!")
        
        # Run all CLI tests
        print("\n🧪 Running all CLI integration tests...")
        all_cli_result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration'], 
                                      capture_output=True, text=True)
        
        if all_cli_result.returncode == 0:
            print("✅ All CLI integration tests pass!")
            print(f"📊 CLI tests: {all_cli_result.stdout.count('PASSED')} passed")
        else:
            print(f"⚠️  Some CLI tests failing (exit code: {all_cli_result.returncode})")
            
    else:
        print(f"\n⚠️  Test still failing (exit code: {result.returncode})")
        
        # Show the actual error
        error_lines = [line for line in result.stdout.split('\n') if 'Error:' in line or 'assert' in line]
        if error_lines:
            print("🐛 Error details:")
            for line in error_lines[-3:]:  # Last 3 error lines
                print(f"  {line}")
    
    # Run full test suite to check overall health
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite passes")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        print("⚠️  Full test suite has some issues")
        # Extract the summary line
        lines = full_result.stdout.split('\n')
        summary_line = [line for line in lines if 'failed' in line and 'passed' in line]
        if summary_line:
            print(f"📊 {summary_line[0]}")
        
        # If query tests are still failing, show those specifically
        query_failures = [line for line in lines if 'TestCLIIntegration' in line or 'query' in line]
        if query_failures:
            print("🔍 Query-related failures:")
            for line in query_failures[:3]:  # First 3
                print(f"  {line}")

if __name__ == "__main__":
    main()
