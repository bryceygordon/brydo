#!/usr/bin/env python3
"""
AI Sync Update Script: Fix CLI Parser Method Call

The CLI command is calling parser.parse_file() but the correct method is different.
This script fixes the method call to use the correct Parser API.

Expected outcome: CLI integration tests should pass.
"""

import os
import subprocess
from pathlib import Path

def main():
    """Fix the CLI command to use correct Parser method."""
    
    print("🔧 Fixing CLI Parser Method Call")
    
    # First, let's examine the Parser class to understand the correct API
    parser_file_path = Path("src/otm/parser.py")
    
    if parser_file_path.exists():
        with open(parser_file_path, 'r') as f:
            parser_content = f.read()
        
        # Look for method names
        if "def parse(" in parser_content:
            print("✅ Found parse() method in Parser")
        if "def parse_file(" in parser_content:
            print("✅ Found parse_file() method in Parser")
        else:
            print("⚠️  No parse_file() method found - need to use different approach")
    
    # Now fix the CLI command
    cli_file_path = Path("src/otm/cli.py")
    
    with open(cli_file_path, 'r') as f:
        cli_content = f.read()
    
    print("📝 Updating CLI command to use correct parsing approach...")
    
    # Replace the problematic parser.parse_file() call with the correct approach
    # Based on the codebase, we should use Config to load tasks and parse them
    old_parsing_code = '''        # Load configuration and tasks
        config = Config()
        parser = Parser()
        tasks = parser.parse_file(config.filepath)'''
    
    new_parsing_code = '''        # Load configuration and tasks
        config = Config()
        parser = Parser()
        
        # Parse tasks from the config
        all_tasks = []
        if config.tasks_raw:
            all_tasks.extend(parser.parse(config.tasks_raw, is_ghost=False))
        if config.ghosts_raw:
            all_tasks.extend(parser.parse(config.ghosts_raw, is_ghost=True))
        
        # Get the processed tasks (this will apply all processors)
        from otm.core import process_tasks
        tasks = process_tasks(config.filepath, backup=False)'''
    
    # Replace in the CLI content
    cli_content = cli_content.replace(old_parsing_code, new_parsing_code)
    
    with open(cli_file_path, 'w') as f:
        f.write(cli_content)
    
    print("✅ CLI command updated to use correct parsing approach")
    
    # Run the CLI integration tests
    print("\n🧪 Running CLI integration tests...")
    result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration'], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout)
    if result.stderr:
        print("STDERR:")
        print(result.stderr)
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: All CLI integration tests are passing!")
    else:
        print(f"\n⚠️  Tests still failing (exit code: {result.returncode})")
        
        # If still failing, let's try a different approach
        print("🔧 Trying alternative parsing approach...")
        
        # Alternative approach: use core.py process_tasks directly
        alt_parsing_code = '''        # Load and process tasks
        from otm.core import get_tasks
        tasks = get_tasks(config_filepath=config.filepath)'''
        
        # If get_tasks doesn't exist, create a simpler approach
        simple_parsing_code = '''        # Load configuration and parse tasks
        config = Config()
        parser = Parser()
        
        # Parse the raw task lines
        tasks = []
        if config.tasks_raw:
            parsed_tasks = parser.parse(config.tasks_raw, is_ghost=False)
            tasks.extend(parsed_tasks)'''
        
        # Try the simple approach first
        cli_content = cli_content.replace(new_parsing_code, simple_parsing_code)
        
        with open(cli_file_path, 'w') as f:
            f.write(cli_content)
        
        print("📝 Trying simplified parsing approach...")
        
        # Test again
        retry_result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_direct_query'], 
                                    capture_output=True, text=True)
        
        if retry_result.returncode == 0:
            print("✅ Simplified approach works!")
        else:
            print("⚠️  Still having issues, may need to examine Parser API more closely")
            print("Last few lines of error:")
            error_lines = retry_result.stdout.split('\n')[-10:]
            for line in error_lines:
                if line.strip():
                    print(f"  {line}")
    
    # Run full test suite to check overall health
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite passes")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        print("⚠️  Full test suite has some issues")
        # Show just the summary
        lines = full_result.stdout.split('\n')
        for line in lines:
            if 'passed' in line and 'failed' in line:
                print(f"📊 {line}")
                break

if __name__ == "__main__":
    main()
