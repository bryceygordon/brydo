#!/usr/bin/env python3
"""
Fix the missing processor loop in process_tasks
"""
import os

def fix_missing_processor_loop():
    """Add the missing processor loop to process_tasks"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Find process_tasks function
    if 'def process_tasks(' in content:
        # Look for where we should add the processor loop
        # It should be after get_tasks but before the multi-section writing
        
        insertion_point = 'config = Config(filepath=todo_filepath)\n    processed_tasks = get_tasks(todo_filepath)\n    composer = Composer()'
        
        if insertion_point in content:
            # Add the complete processor setup and loop
            processor_setup = '''config = Config(filepath=todo_filepath)
    processed_tasks = get_tasks(todo_filepath)
    composer = Composer()

    # Set up processors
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
            processor.process(processed_tasks)'''

            content = content.replace(insertion_point, processor_setup)
            print("✅ Added complete processor setup and loop")
        else:
            print("❌ Could not find insertion point for processor loop")
            return False
    
    with open(core_file, 'w') as f:
        f.write(content)
    
    return True

def main():
    """Fix the missing processor loop"""
    print("🔧 Fixing missing processor loop...")
    
    if fix_missing_processor_loop():
        print("🎉 Processor loop added!")
    else:
        print("❌ Failed to add processor loop")

if __name__ == "__main__":
    main()
    
    # Test the fix
    print("\n🧪 Testing the fix...")
    os.system("pytest tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_maintain_numbers -xvs")
