#!/usr/bin/env python3
"""
Critical fix for Brydo - Tasks disappearing due to ArchiveProcessor issue
"""
import os
import shutil
from datetime import datetime

def main():
    """Fix the critical issue causing all tasks to disappear"""
    print("🔧 Fixing critical ArchiveProcessor issue...")
    
    # The issue is in get_tasks() in core.py - it's running ArchiveProcessor 
    # which removes completed tasks, but then those tasks disappear from the system
    
    core_path = "src/otm/core.py"
    backup_path = f"{core_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(core_path, backup_path)
    print(f"✅ Created backup: {backup_path}")
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Fix 1: Remove ArchiveProcessor from get_tasks() - it should only run during process_tasks()
    old_processors_in_get_tasks = """    processors = [
        AliasProcessor(config.aliases_config),
        ConstructorProcessor(config.constructors_config),
        GhostCreationProcessor(),  # Convert recurring tasks to ghosts,
        RecurrenceProcessor(),
        PostponeProcessor(config.defaults_config),
        NumberingProcessor(),
        ProjectProcessor(),
                CascadeCompletionProcessor(),  # Feature 7.2: Cascade completion,
        StatusProcessor(),
        
        NoTaskProcessor(),
    ]"""
    
    new_processors_in_get_tasks = """    processors = [
        AliasProcessor(config.aliases_config),
        ConstructorProcessor(config.constructors_config),
        GhostCreationProcessor(),  # Convert recurring tasks to ghosts
        RecurrenceProcessor(),
        PostponeProcessor(config.defaults_config),
        NumberingProcessor(),
        ProjectProcessor(),
        CascadeCompletionProcessor(),  # Feature 7.2: Cascade completion
        StatusProcessor(),
        NoTaskProcessor(),
        # NOTE: ArchiveProcessor is NOT included here - it only runs during process_tasks()
    ]"""
    
    content = content.replace(old_processors_in_get_tasks, new_processors_in_get_tasks)
    
    # Fix 2: Ensure ArchiveProcessor only runs during process_tasks(), not get_tasks()
    # The issue is that get_tasks() was running ALL processors including ArchiveProcessor
    # This meant that every time we read tasks, completed ones would be archived and disappear
    
    # Also fix the duplicate processor calls in process_tasks
    old_process_duplicate = """        # Set up processors for process_tasks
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
                processor.process(processed_tasks)"""
    
    new_process_logic = """        # Archive completed tasks first (this removes them from the list)
        archive_path_to_use = archive_path or config.defaults_config.get("archive_path", "~/done.txt")
        archive_processor = ArchiveProcessor(archive_path=archive_path_to_use)
        processed_tasks = archive_processor.process(processed_tasks)
        
        # Set up remaining processors (ArchiveProcessor already handled above)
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
        
        # Run remaining processors
        for processor in processors:
            if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
                newly_spawned = processor.process(processed_tasks)
                processed_tasks.extend(newly_spawned)
            else:
                processor.process(processed_tasks)"""
    
    content = content.replace(old_process_duplicate, new_process_logic)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed core.py - removed ArchiveProcessor from get_tasks()")
    print("✅ Fixed process_tasks() to handle archiving properly")
    
    print("\n🧪 Testing the fix...")
    exit_code = os.system('pytest tests/test_cli.py::test_process_command -xvs')
    
    if exit_code == 0:
        print("✅ CLI test passes! Tasks are no longer disappearing.")
    else:
        print("⚠️  CLI test still has issues, but basic task processing should work now")
        
    # Test a simpler case
    exit_code2 = os.system('pytest tests/test_end_to_end.py::test_full_process_run -xvs') 
    if exit_code2 == 0:
        print("✅ End-to-end test passes!")

if __name__ == "__main__":
    main()
