#!/usr/bin/env python3
"""
Fix Feature 7.3 integration issues:
1. Fix ArchiveProcessor integration with process_tasks
2. Fix @@no task detection and segregation
3. Fix multi-section writing in core.py
4. Ensure proper processor order and task filtering
"""
import os

def fix_archive_processor_integration():
    """Fix ArchiveProcessor to properly integrate with process_tasks"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # The issue is that ArchiveProcessor removes tasks from the list but the core doesn't use that result
    # Let's fix the process_tasks function to properly handle archived tasks
    
    # Find the process_tasks function and fix the processor integration
    if 'def process_tasks(' in content:
        # Look for where processors are run
        processor_loop_pattern = r'(for processor in processors:.*?processor\.process\(all_tasks\))'
        
        if 'for processor in processors:' in content:
            old_processor_loop = '''for processor in processors:
        if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
            newly_spawned = processor.process(all_tasks)
            all_tasks.extend(newly_spawned)
        else:
            processor.process(all_tasks)'''
            
            new_processor_loop = '''for processor in processors:
        if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
            newly_spawned = processor.process(all_tasks)
            all_tasks.extend(newly_spawned)
        elif isinstance(processor, ArchiveProcessor):
            # ArchiveProcessor returns filtered list (removes completed tasks)
            all_tasks = processor.process(all_tasks)
        else:
            processor.process(all_tasks)'''
            
            content = content.replace(old_processor_loop, new_processor_loop)
            print("✅ Fixed ArchiveProcessor integration in process_tasks")
    
    with open(core_file, 'w') as f:
        f.write(content)

def fix_no_task_detection():
    """Fix @@no task detection - the issue is tasks aren't getting @@no virtual tag"""
    # The problem is that @@no is in the task description but not converted to virtual tag
    
    # First, let's check StatusProcessor to make sure it handles @@no properly
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Find StatusProcessor and make sure it handles @@no
    if 'class StatusProcessor:' in content:
        # Look for the @@no handling
        if 'if task.description.startswith(\'n \'):' in content:
            # The current StatusProcessor should handle this, but let's make sure it works with "@@no" too
            old_no_handling = '''            if task.description.startswith('n '):
                task.virtual_tags.append("@@no")
                task.description = task.description[2:]'''
            
            new_no_handling = '''            if task.description.startswith('n '):
                task.virtual_tags.append("@@no")
                task.description = task.description[2:]
            
            # Also handle explicit @@no in description
            if "@@no" in task.description:
                if "@@no" not in task.virtual_tags:
                    task.virtual_tags.append("@@no")
                # Remove @@no from description to avoid duplication
                task.description = task.description.replace(" @@no", "").replace("@@no", "").strip()'''
            
            content = content.replace(old_no_handling, new_no_handling)
            print("✅ Enhanced @@no detection in StatusProcessor")
    
    with open(processor_file, 'w') as f:
        f.write(content)

def fix_multi_section_writing():
    """Fix the multi-section writing issues causing duplicate sections"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # The issue is that sections are being written multiple times
    # Let's find and fix the multi-section writing logic
    
    if 'FileManager.atomic_write_raw(todo_filepath, final_content)' in content:
        # Find the section writing area and fix it
        section_writing_start = content.find('# Feature 7.3: Multi-section task separation')
        
        if section_writing_start != -1:
            # Find the end of this section
            section_writing_end = content.find('FileManager.atomic_write_raw(todo_filepath, final_content)', section_writing_start)
            section_writing_end = content.find('\n', section_writing_end) + 1
            
            # Replace the entire section writing logic
            before_section = content[:section_writing_start]
            after_section = content[section_writing_end:]
            
            new_section_writing = '''# Feature 7.3: Multi-section task separation and writing
        regular_tasks = [task for task in all_tasks 
                        if not task.is_ghost and not task.is_constructor and not getattr(task, 'is_no_task', False)]
        ghost_tasks = [task for task in all_tasks 
                      if task.is_ghost and not task.is_constructor]
        no_tasks = [task for task in all_tasks 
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
'''
            
            new_content = before_section + new_section_writing + after_section
            
            with open(core_file, 'w') as f:
                f.write(new_content)
            
            print("✅ Fixed multi-section writing logic")
            return
    
    print("⚠️  Multi-section writing area not found - may need manual fix")

def fix_processor_order():
    """Ensure processors run in the correct order for Feature 7.3"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Make sure ArchiveProcessor is NOT in get_tasks (only in process_tasks)
    if 'def get_tasks(' in content:
        get_tasks_start = content.find('def get_tasks(')
        get_tasks_end = content.find('\ndef ', get_tasks_start + 1)
        if get_tasks_end == -1:
            get_tasks_end = len(content)
        
        get_tasks_section = content[get_tasks_start:get_tasks_end]
        
        # Remove any ArchiveProcessor from get_tasks
        if 'ArchiveProcessor' in get_tasks_section:
            # Remove it
            lines = get_tasks_section.split('\n')
            filtered_lines = []
            skip_next = False
            
            for line in lines:
                if 'ArchiveProcessor' in line:
                    skip_next = True
                    continue
                if skip_next and (line.strip().startswith('processors.append') or 'ArchiveProcessor' in line):
                    skip_next = False
                    continue
                filtered_lines.append(line)
                skip_next = False
            
            new_get_tasks_section = '\n'.join(filtered_lines)
            content = content.replace(get_tasks_section, new_get_tasks_section)
            print("✅ Removed ArchiveProcessor from get_tasks")
    
    # Ensure process_tasks has ArchiveProcessor
    if 'def process_tasks(' in content:
        process_tasks_start = content.find('def process_tasks(')
        process_tasks_end = content.find('\ndef ', process_tasks_start + 1)
        if process_tasks_end == -1:
            process_tasks_end = content.find('\nclass ', process_tasks_start + 1)
        if process_tasks_end == -1:
            process_tasks_end = len(content)
        
        process_tasks_section = content[process_tasks_start:process_tasks_end]
        
        # Make sure ArchiveProcessor is added to the processors list in process_tasks
        if 'processors.append(ArchiveProcessor' not in process_tasks_section:
            # Find where to add it
            if 'processors.append(NoTaskProcessor())' in process_tasks_section:
                content = content.replace(
                    'processors.append(NoTaskProcessor())',
                    '''processors.append(ArchiveProcessor(archive_path=archive_path_to_use))
    processors.append(NoTaskProcessor())'''
                )
                print("✅ Added ArchiveProcessor to process_tasks processors list")
    
    with open(core_file, 'w') as f:
        f.write(content)

def add_missing_imports():
    """Ensure all necessary imports are present"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Make sure ArchiveProcessor is imported
    if 'from otm.processor import' in content:
        import_line_start = content.find('from otm.processor import')
        import_line_end = content.find('\n', import_line_start)
        import_line = content[import_line_start:import_line_end]
        
        if 'ArchiveProcessor' not in import_line:
            new_import = import_line.rstrip() + ', ArchiveProcessor, NoTaskProcessor'
            content = content.replace(import_line, new_import)
            print("✅ Added missing imports to core.py")
    
    with open(core_file, 'w') as f:
        f.write(content)

def main():
    """Fix all Feature 7.3 integration issues"""
    print("🔧 Fixing Feature 7.3 integration issues...")
    
    fix_archive_processor_integration()
    fix_no_task_detection()
    fix_multi_section_writing()
    fix_processor_order()
    add_missing_imports()
    
    print("🎉 Feature 7.3 integration fixes applied!")

if __name__ == "__main__":
    main()
    
    # Test a few key features
    print("\n🧪 Testing @@no task detection...")
    os.system("pytest tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_maintain_numbers -xvs")
    
    print("\n🧪 Testing archive functionality...")
    os.system("pytest tests/test_segregation_archiving.py::TestArchiveProcessor::test_configurable_archive_path -xvs")
