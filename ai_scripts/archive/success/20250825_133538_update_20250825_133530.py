#!/usr/bin/env python3
"""
Fix two issues:
1. Completed tasks (x prefix) not archiving to done.txt
2. Reduce warning spam from missing optional sections
"""

def main():
    """Fix completion and warnings issues."""
    
    print("🔧 Fixing task completion and reducing warnings...")
    
    # 1. First, let's check your current todo.txt and add missing sections
    todo_content_template = """###---todo---###
{existing_tasks}
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---no---###
###---no end---###

###---constructors---###
###---constructors end---###

###---tags---###
###---tags end---###

###---alias---###
###---alias end---###

###---default values---###
validation_enabled: true
strict_mode: false
archive_path: ~/done.txt
postpone: 7d
expose_virtual_tags: false
###---default values end---###

###---queries---###
###---queries end---###

###---colors---###
###---colors end---###
"""
    
    # 2. Update your todo.txt file to include all sections
    print("📝 Updating ~/todo.txt to include all sections...")
    
    import os
    
    todo_path = os.path.expanduser("~/todo.txt")
    
    # Read existing tasks
    existing_tasks = ""
    if os.path.exists(todo_path):
        with open(todo_path, 'r') as f:
            content = f.read()
        
        # Extract existing tasks from todo section
        import re
        todo_match = re.search(r'###---todo---###\n(.*?)\n###---todo end---###', content, re.DOTALL)
        if todo_match:
            existing_tasks = todo_match.group(1).strip()
    
    # Write updated file with all sections
    updated_content = todo_content_template.format(existing_tasks=existing_tasks)
    
    # Create backup first
    if os.path.exists(todo_path):
        import shutil
        from datetime import datetime
        backup_path = f"{todo_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2(todo_path, backup_path)
        print(f"✅ Created backup: {backup_path}")
    
    with open(todo_path, 'w') as f:
        f.write(updated_content)
    
    print(f"✅ Updated {todo_path} with all sections")
    
    # 3. Test the completion issue
    print("\n🧪 Testing task completion...")
    
    # Add a test completed task
    test_completed_task = "x 2025-08-25 Test completed task @test"
    
    # Read current content
    with open(todo_path, 'r') as f:
        content = f.read()
    
    # Add test task to todo section
    todo_section_start = content.find("###---todo---###")
    todo_section_end = content.find("###---todo end---###")
    
    if todo_section_start != -1 and todo_section_end != -1:
        # Insert test task
        insertion_point = content.find("\n", todo_section_start) + 1
        content = content[:insertion_point] + test_completed_task + "\n" + content[insertion_point:]
        
        with open(todo_path, 'w') as f:
            f.write(content)
        
        print(f"✅ Added test completed task: {test_completed_task}")
    
    # 4. Instructions for testing
    print("\n🔍 Debug Instructions:")
    print("1. Check your current todo.txt:")
    print("   cat ~/todo.txt")
    print()
    print("2. Run process to test archiving:")
    print("   bd process ~/todo.txt")
    print()
    print("3. Check if done.txt was created:")
    print("   cat ~/done.txt")
    print()
    print("4. If archiving still doesn't work, the issue might be:")
    print("   a) Archive processor not enabled in the pipeline")
    print("   b) Completion detection logic not working") 
    print("   c) Archive path configuration not being read")
    print()
    
    # 5. Create a simple test script
    test_script = '''#!/usr/bin/env python3
"""
Test script to debug completion archiving
"""

def test_completion():
    """Test if task completion and archiving works."""
    import os
    from otm.core import get_tasks, process_tasks
    from otm.config import Config
    
    todo_path = os.path.expanduser("~/todo.txt")
    done_path = os.path.expanduser("~/done.txt")
    
    print("=== BEFORE PROCESSING ===")
    print(f"Todo.txt exists: {os.path.exists(todo_path)}")
    print(f"Done.txt exists: {os.path.exists(done_path)}")
    
    if os.path.exists(todo_path):
        with open(todo_path, 'r') as f:
            content = f.read()
        print("\\nTodo.txt content:")
        print(content[:500])  # First 500 chars
        
        # Check for completed tasks (x prefix)
        completed_lines = [line for line in content.split('\\n') if line.strip().startswith('x ')]
        print(f"\\nFound {len(completed_lines)} completed tasks:")
        for line in completed_lines:
            print(f"  - {line}")
    
    print("\\n=== PROCESSING ===")
    try:
        process_tasks(todo_path)
        print("✅ Processing completed")
    except Exception as e:
        print(f"❌ Processing failed: {e}")
        return
    
    print("\\n=== AFTER PROCESSING ===")
    print(f"Done.txt exists: {os.path.exists(done_path)}")
    
    if os.path.exists(done_path):
        with open(done_path, 'r') as f:
            done_content = f.read()
        print("\\nDone.txt content:")
        print(done_content)
    else:
        print("❌ done.txt was not created")
        
        # Check config
        try:
            config = Config(todo_path)
            archive_path = config.defaults_config.get('archive_path')
            print(f"\\nConfig archive_path: {archive_path}")
        except Exception as e:
            print(f"❌ Config error: {e}")

if __name__ == "__main__":
    test_completion()
'''
    
    with open("test_completion.py", 'w') as f:
        f.write(test_script)
    
    print("✅ Created test_completion.py")
    print()
    print("🚀 Run this to debug the completion issue:")
    print("   python test_completion.py")
    
    return True

if __name__ == "__main__":
    main()
