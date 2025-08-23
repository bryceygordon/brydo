# Create a simple Python script to update core.py
import re

# Read the file
with open('src/otm/core.py', 'r') as f:
    content = f.read()

# Find the process_tasks function and update it
old_pattern = r'(def process_tasks.*?)\n(.*?)regular_tasks = \[task for task in processed_tasks if not task.is_ghost and not task.is_constructor\]\n(.*?)composed_todo_lines = composer.compose_lines\(regular_tasks\)\n(.*?)final_content = _read_and_replace_section\(todo_filepath, composed_todo_lines, '\''todo'\''\)\n(.*?)FileManager.atomic_write_raw\(todo_filepath, final_content\)'

new_text = r'''\1
\2# Separate regular tasks and ghost tasks
        regular_tasks = [task for task in processed_tasks 
                        if not task.is_ghost and not task.is_constructor]
        ghost_tasks = [task for task in processed_tasks 
                      if task.is_ghost and not task.is_constructor]
        
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        
        # Update both sections
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        final_content = _read_and_replace_section(todo_filepath, composed_ghost_lines, 'ghosts')
        
        FileManager.atomic_write_raw(todo_filepath, final_content)'''

# Apply the replacement
content = re.sub(old_pattern, new_text, content, flags=re.DOTALL)

# Write back
with open('src/otm/core.py', 'w') as f:
    f.write(content)

print("✅ Updated core.py")
