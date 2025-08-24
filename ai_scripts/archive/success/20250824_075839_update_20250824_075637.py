#!/usr/bin/env python3
"""
Fix the variable name error in process_tasks function
"""
import os

def fix_variable_name_error():
    """Fix the all_tasks vs processed_tasks variable name error"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Replace all instances of 'all_tasks' with 'processed_tasks' in the process_tasks function
    content = content.replace('all_tasks', 'processed_tasks')
    
    # Also make sure we have the processor loop that creates processed_tasks
    if 'processed_tasks = get_tasks(todo_filepath)' in content and 'for processor in processors:' not in content:
        # We need to add the processor loop back
        replacement_section = '''processed_tasks = get_tasks(todo_filepath)
    composer = Composer()

    # Feature 7.3: Add ArchiveProcessor with configurable path
    archive_path_to_use = archive_path or config.defaults_config.get("archive_path", "~/done.txt")
    processors.append(ArchiveProcessor(archive_path=archive_path_to_use))
    processors.append(NoTaskProcessor())
    
    # Run all processors
    for processor in processors:
        if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
            newly_spawned = processor.process(processed_tasks)
            processed_tasks.extend(newly_spawned)
        elif isinstance(processor, ArchiveProcessor):
            # ArchiveProcessor returns filtered list (removes completed tasks)
            processed_tasks = processor.process(processed_tasks)
        else:
            processor.process(processed_tasks)

    # Feature 7.3: Multi-section task separation and writing'''
        
        content = content.replace(
            '''processed_tasks = get_tasks(todo_filepath)
    composer = Composer()

    # Separate regular tasks and ghost tasks
    # Feature 7.3: Multi-section task separation and writing''',
            replacement_section
        )
        print("✅ Added missing processor loop")
    
    with open(core_file, 'w') as f:
        f.write(content)
    
    print("✅ Fixed variable name error")

def main():
    """Fix the variable name issue"""
    print("🔧 Fixing variable name error...")
    
    fix_variable_name_error()
    
    print("🎉 Variable name fixed!")

if __name__ == "__main__":
    main()
    
    # Test the fix
    print("\n🧪 Testing the fix...")
    os.system("pytest tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_maintain_numbers -xvs")
