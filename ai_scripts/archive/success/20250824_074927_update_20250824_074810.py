#!/usr/bin/env python3
"""
Fix create_task_with_defaults function and ArchiveProcessor task formatting
"""
import os

def fix_create_task_with_defaults():
    """Fix the create_task_with_defaults function to respect description parameter"""
    test_utils_file = "tests/test_utils.py"
    
    with open(test_utils_file, 'r') as f:
        content = f.read()
    
    # Find and fix the create_task_with_defaults function
    old_function = '''def create_task_with_defaults(**overrides: Any) -> Task:
    """
    Create a task with sensible defaults.
    
    Args:
        **overrides: Attributes to override defaults
        
    Returns:
        Task object with defaults applied
    """
    defaults = {
        'raw_line': 'Test task',
        'description': 'Test task',
        'number': None,
        'is_completed': False,
        'priority': 0,
        'tags': [],
        'virtual_tags': [],
        'is_ghost': False,
        'is_constructor': False
    }
    defaults.update(overrides)
    return Task(**defaults)'''

    new_function = '''def create_task_with_defaults(**overrides: Any) -> Task:
    """
    Create a task with sensible defaults.
    
    Args:
        **overrides: Attributes to override defaults
        
    Returns:
        Task object with defaults applied
    """
    defaults = {
        'raw_line': 'Test task',
        'description': 'Test task',
        'number': None,
        'is_completed': False,
        'priority': 0,
        'tags': [],
        'virtual_tags': [],
        'is_ghost': False,
        'is_constructor': False
    }
    defaults.update(overrides)
    
    # If description is overridden, also update raw_line to match
    if 'description' in overrides and 'raw_line' not in overrides:
        defaults['raw_line'] = overrides['description']
    
    return Task(**defaults)'''

    content = content.replace(old_function, new_function)
    
    with open(test_utils_file, 'w') as f:
        f.write(content)
    
    print("✅ Fixed create_task_with_defaults to respect description parameter")

def fix_archive_processor_task_formatting():
    """Fix ArchiveProcessor to properly format tasks for archive"""
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Find and improve the _archive_tasks method
    old_archive_section = '''        for task in completed_tasks:
            # Add done tag if not present
            if not any(done_tag in str(tag) for tag in task.tags):
                task.tags.append(done_tag)
            
            # Format for archive (keep original format but ensure completion)
            archive_line = task.raw_line
            if not archive_line.startswith('x '):
                archive_line = 'x ' + archive_line
            
            archive_lines.append(archive_line)'''

    new_archive_section = '''        for task in completed_tasks:
            # Add done tag if not present
            if not any(done_tag in str(tag) for tag in task.tags):
                task.tags.append(done_tag)
            
            # Format for archive - reconstruct the line properly
            archive_parts = []
            
            # Add completion marker
            archive_parts.append('x')
            
            # Add task number if present
            if task.number:
                archive_parts.append(str(task.number))
            
            # Add description
            archive_parts.append(task.description)
            
            # Add tags
            if task.tags:
                for tag in task.tags:
                    if tag.startswith('@'):
                        archive_parts.append(tag)
                    else:
                        archive_parts.append(f"@{tag}")
            
            # Join all parts
            archive_line = ' '.join(archive_parts)
            archive_lines.append(archive_line)'''

    content = content.replace(old_archive_section, new_archive_section)
    
    with open(processor_file, 'w') as f:
        f.write(content)
    
    print("✅ Fixed ArchiveProcessor task formatting")

def debug_test_task_creation():
    """Add debug output to understand what's happening"""
    test_file = "tests/test_segregation_archiving.py"
    
    with open(test_file, 'r') as f:
        content = f.read()
    
    # Add debug output to the test
    old_test_section = '''    def test_archive_processor_directly(self, tmp_path):
        """Test ArchiveProcessor in isolation."""
        # Create completed task
        completed_task = create_task_with_defaults(
            description="Completed task",
            is_completed=True,
            tags=["work"]
        )
        
        archive_path = tmp_path / "test_done.txt"
        
        # Process with ArchiveProcessor
        processor = ArchiveProcessor(archive_path=str(archive_path))
        remaining_tasks = processor.process([completed_task])
        
        # Task should be removed from remaining tasks
        assert len(remaining_tasks) == 0
        
        # Archive file should exist and contain the task
        assert archive_path.exists()
        archive_content = archive_path.read_text()
        assert "Completed task" in archive_content'''

    new_test_section = '''    def test_archive_processor_directly(self, tmp_path):
        """Test ArchiveProcessor in isolation."""
        # Create completed task
        completed_task = create_task_with_defaults(
            description="Completed task",
            is_completed=True,
            tags=["work"]
        )
        
        # Debug: Check what we created
        print(f"Created task description: {completed_task.description}")
        print(f"Created task raw_line: {completed_task.raw_line}")
        print(f"Created task tags: {completed_task.tags}")
        
        archive_path = tmp_path / "test_done.txt"
        
        # Process with ArchiveProcessor
        processor = ArchiveProcessor(archive_path=str(archive_path))
        remaining_tasks = processor.process([completed_task])
        
        # Task should be removed from remaining tasks
        assert len(remaining_tasks) == 0
        
        # Archive file should exist and contain the task
        assert archive_path.exists()
        archive_content = archive_path.read_text()
        print(f"Archive content: {repr(archive_content)}")
        
        assert "Completed task" in archive_content'''

    content = content.replace(old_test_section, new_test_section)
    
    with open(test_file, 'w') as f:
        f.write(content)
    
    print("✅ Added debug output to test")

def main():
    """Fix the task creation and archiving issues"""
    print("🔧 Fixing task creation and archiving...")
    
    fix_create_task_with_defaults()
    fix_archive_processor_task_formatting()
    debug_test_task_creation()
    
    print("🎉 Applied fixes!")

if __name__ == "__main__":
    main()
    
    # Test with debug output
    print("\n🧪 Testing with debug output...")
    os.system("pytest tests/test_segregation_archiving.py::TestDirectProcessorFunctionality::test_archive_processor_directly -xvs")
