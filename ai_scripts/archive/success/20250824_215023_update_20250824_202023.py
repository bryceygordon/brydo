#!/usr/bin/env python3
"""
Fixes the final AttributeError in tests/test_display_system.py.

In a previous step, the method 'colorize_task' was renamed to
'colorize_task_line' and its signature was changed, but the corresponding
tests were not updated. This script patches the test file to call the new
method with the correct arguments, resolving the final test failure.
"""
import os
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.bak"
        shutil.copy2(filepath, backup_path)
        print(f"Created backup at {backup_path}")

def fix_display_system_tests(test_file_path="tests/test_display_system.py"):
    """
    Updates test calls to match the new method signature.
    """
    print(f"Aligning tests in {test_file_path} with new method signature...")
    backup_file(test_file_path)

    try:
        with open(test_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {test_file_path} not found.")
        return False

    # The test calls the old method 'colorize_task(task)'
    # The new method is 'colorize_task_line(task, line)'
    # For the purpose of these specific tests, passing task.description as the line is sufficient.
    old_call = "display.colorize_task(task)"
    new_call = "display.colorize_task_line(task, task.description)"
    
    if old_call not in content:
        print("Warning: Could not find any calls to the old method. File may be already fixed.")
        return True

    new_content = content.replace(old_call, new_call)

    try:
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully patched {test_file_path}.")
        return True
    except IOError as e:
        print(f"Error writing to {test_file_path}: {e}")
        return False

def main():
    """Main function to apply the patch and run tests."""
    test_file = "tests/test_display_system.py"
    if not os.path.exists(test_file):
        print(f"Fatal: {test_file} not found.")
        return
        
    success = fix_display_system_tests(test_file)
    
    if success:
        print("\nFinal alignment patch applied. Running tests...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The project is fully repaired!")
        else:
            print("\n❌ Tests still failed.")
    else:
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
