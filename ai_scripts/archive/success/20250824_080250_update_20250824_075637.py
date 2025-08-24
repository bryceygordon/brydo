#!/usr/bin/env python3
"""
Fix syntax error in core.py and properly reconstruct process_tasks
"""
import os

def fix_process_tasks_function():
    """Completely reconstruct the process_tasks function"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Find the process_tasks function and replace it entirely
    process_start = content.find('def process_tasks(')
    if process_start == -1:
        print("❌ process_tasks function not found")
        return False
    
    # Find the end of the function (next function or end of file)
    next_func = content.find('\ndef ', process_start + 1)
    if next_func == -1:
        next_func = len(content)
    
    # Extract everything before and after the function
    before_function = content[:process_start]
    after_function = content[next_func:]
    
    # Create a completely new process_tasks function
    new_process_tasks = '''def process_tasks(todo_filepath, backup=False, archive_path=None):
    if not acquire_lock(): 
        sys.exit(1)
    
    try:
        if backup:
            backup_path = f"{todo_filepath}.bak"
            shutil.copy2(todo_filepath, backup_path)
            logger.info(f"Created backup at {backup_path}")

        config = Config(filepath=todo_filepath)
        processed_tasks = get_tasks(todo_filepath)
        composer = Composer()

        # Set up processors for process_tasks
        processors = [
            AliasProcessor(config.aliases_config),
            ConstructorProcessor(config.constructors_config),
            GhostCreationProcessor(),  # Convert recurring tasks to ghosts
            RecurrenceProcessor(),
            PostponeProcessor(config.defaults_config),
            NumberingProcessor(),
            ProjectProcessor(),
            CascadeCompletionProcessor(),  # Feature 7.2: Cascade completion
            StatusProcessor(),
            NoTaskProcessor()
        ]

        # Feature 7.3: Add ArchiveProcessor with configurable path
        archive_path_to_use = archive_path or config.defaults_config.get("archive_path", "~/done.txt")
        processors.append(ArchiveProcessor(archive_path=archive_path_to_use))
        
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

        # Feature 7.3: Multi-section task separation and writing
        regular_tasks = [task for task in processed_tasks 
                        if not task.is_ghost and not task.is_constructor and not getattr(task, 'is_no_task', False)]
        ghost_tasks = [task for task in processed_tasks 
                      if task.is_ghost and not task.is_constructor]
        no_tasks = [task for task in processed_tasks 
                   if getattr(task, 'is_no_task', False)]
        
        # Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        composed_no_lines = composer.compose_lines(no_tasks)
        
        # Write all sections in one pass
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        final_content = _read_and_replace_section(todo_filepath, composed_ghost_lines, 'ghosts')
        if no_tasks:  # Only write no section if there are @@no tasks
            final_content = _read_and_replace_section(todo_filepath, composed_no_lines, 'no')
        
        FileManager.atomic_write_raw(todo_filepath, final_content)

    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
    finally:
        release_lock()

'''
    
    # Reconstruct the file
    new_content = before_function + new_process_tasks + after_function
    
    with open(core_file, 'w') as f:
        f.write(new_content)
    
    print("✅ Completely reconstructed process_tasks function")
    return True

def main():
    """Fix the syntax error and reconstruct process_tasks"""
    print("🔧 Fixing syntax error and reconstructing process_tasks...")
    
    if fix_process_tasks_function():
        print("🎉 process_tasks function fixed!")
    else:
        print("❌ Failed to fix process_tasks function")

if __name__ == "__main__":
    main()
    
    # Test the fix
    print("\n🧪 Testing the fix...")
    os.system("pytest tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_maintain_numbers -xvs")
