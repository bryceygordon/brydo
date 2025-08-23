#!/usr/bin/env python3
"""
Fix the end-to-end test to handle ghost sections properly
"""
import os

def fix_end_to_end_test():
    """Fix the test assertion to properly filter out section markers"""
    filepath = "tests/test_end_to_end.py"
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # The current filter isn't working because section markers are getting concatenated
    # Let's replace the filtering logic entirely
    
    old_assertion_block = '''    # --- CORRECTED ASSERTION ---
    # Filter out the section markers so we only test the task content.
    task_lines_only = [
        line for line in final_content_lines
        if (line.strip() and
            not line.startswith("###---") and
            not line.endswith("---###"))
    ]

    expected_content = [
        "4 a higher priority task p:5 c:2025-08-20",
        "1 task with priority p:1 c:2025-08-20",
        "3 task with a due date c:2025-08-20 d:2025-08-25",
        "2 a simple task with no attributes c:2025-08-20",
    ]
    assert set(task_lines_only) == set(expected_content)'''

    new_assertion_block = '''    # --- CORRECTED ASSERTION ---
    # Filter out the section markers so we only test the task content.
    task_lines_only = []
    for line in final_content_lines:
        line = line.strip()
        if (line and 
            not line.startswith("###---") and 
            not line.endswith("---###") and
            line != ""):
            task_lines_only.append(line)

    expected_content = [
        "4 a higher priority task p:5 c:2025-08-20",
        "1 task with priority p:1 c:2025-08-20", 
        "3 task with a due date c:2025-08-20 d:2025-08-25",
        "2 a simple task with no attributes c:2025-08-20",
    ]
    
    # Debug output to see what we're getting
    print(f"Filtered lines: {task_lines_only}")
    print(f"Expected lines: {expected_content}")
    
    assert set(task_lines_only) == set(expected_content)'''

    content = content.replace(old_assertion_block, new_assertion_block)
    
    with open(filepath, 'w') as f:
        f.write(content)
    
    print("✅ Fixed end-to-end test filtering")

def main():
    fix_end_to_end_test()
    print("🎉 End-to-end test fixed!")

if __name__ == "__main__":
    main()
    
    # Run the specific failing test
    os.system("pytest tests/test_end_to_end.py::test_full_process_run -xvs")
