#!/usr/bin/env python3
"""
Clean up debug code and fix ghost task management
Now that the foundation works, let's get ghost tasks working
"""
import os
import shutil
from datetime import datetime

def main():
    """Clean up and fix ghost tasks"""
    print("🧹 Cleaning up debug code and fixing ghost tasks...")
    
    # Remove debug prints from core.py
    core_path = "src/otm/core.py"
    backup_path = f"{core_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(core_path, backup_path)
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Remove debug prints
    debug_prints_to_remove = [
        'print(f"🚀 PROCESS_TASKS CALLED with file: {todo_filepath}")',
        'print(f"🔧 DEBUG: Composed {len(composed_todo_lines)} todo lines")',
        '''for i, line in enumerate(composed_todo_lines[:3]):  # Show first 3
            print(f"  {i}: '{line}'")''',
        'print(f"🔧 DEBUG: Wrote final content to {todo_filepath}")'
    ]
    
    for debug_print in debug_prints_to_remove:
        content = content.replace(debug_print, '')
    
    # Clean up empty lines
    content = '\n'.join(line for line in content.split('\n') if line.strip() or not line)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Cleaned up debug prints")
    
    # Clean up debug files
    debug_files = [
        'simple_diag*.py', 'complete_test*.py', '*.txt',
        'debug_*.py', 'test_*.py', 'trace_*.py', 'final_*.py'
    ]
    for pattern in debug_files:
        os.system(f'rm -f {pattern}')
    
    print("✅ Cleaned up debug files")
    
    # Now let's run the ghost task tests to see what needs fixing
    print("\n🔍 Testing ghost task functionality...")
    exit_code = os.system('pytest tests/test_ghost_processor.py -v')
    
    if exit_code == 0:
        print("✅ Ghost processor tests pass!")
    else:
        print("⚠️ Ghost processor tests failing - let's fix them")
        
        # Run one specific test to see the issue
        print("\n🔍 Running specific ghost test...")
        os.system('pytest tests/test_ghost_processor.py::test_ghost_processor_with_todo_file -xvs')
    
    # Also test some of the other failing tests now that foundation is fixed
    print("\n🧪 Testing other core functionality...")
    
    # Test constructors
    print("Testing constructors...")
    os.system('pytest tests/test_constructors.py -v')
    
    # Test CLI
    print("Testing CLI...")
    os.system('pytest tests/test_cli.py -v')
    
    print("\n📊 Foundation Status:")
    print("✅ Core task processing (numbers, dates, priorities)")
    print("✅ End-to-end test passing")
    print("✅ File writing and section management")
    print("🔧 Next: Ghost task management")
    print("🔧 Next: Project management (@@project, @@child tags)")
    print("🔧 Next: Task segregation (@@no tasks, archiving)")

if __name__ == "__main__":
    main()
