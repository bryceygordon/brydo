#!/usr/bin/env python3
"""
Create Feature 7.3: Task Segregation & Archiving System
- ArchiveProcessor: Move completed tasks to done.txt
- NoTaskProcessor: Segregate @@no tasks to dedicated section
- Enhanced section management for multi-section files
- @@ghost virtual tags for all ghost section tasks
"""
import os

def create_segregation_archiving_tests():
    """Create comprehensive test suite for Feature 7.3"""
    
    test_content = '''"""
Tests for Feature 7.3: Task Segregation & Archiving System
- ArchiveProcessor: Automatic archiving of completed tasks
- NoTaskProcessor: Segregate @@no tasks to dedicated section
- Enhanced section management and @@ghost virtual tags
"""
import pytest
import os
from datetime import date
from otm.core import process_tasks, get_tasks
from otm.processor import ArchiveProcessor, NoTaskProcessor
from otm.task import Task
from tests.test_utils import (
    assert_task_has_attributes,
    create_task_with_defaults,
    assert_file_has_section
)

class TestArchiveProcessor:
    """Test automatic archiving of completed tasks"""
    
    def test_completed_tasks_move_to_done_file(self, tmp_path, mocked_today):
        """Completed tasks should be moved to done.txt and removed from todo."""
        # Create todo file with completed tasks
        todo_content = """###---todo---###
1 Active task
x 2 Completed task one
x 3 Completed task two @work
4 Another active task
###---todo end---###"""
        
        todo_file = tmp_path / "todo.txt"
        todo_file.write_text(todo_content)
        
        done_file = tmp_path / "done.txt"
        
        # Process with custom done.txt path
        # We'll need to configure the archive path
        process_tasks(str(todo_file), archive_path=str(done_file))
        
        # Check that completed tasks are no longer in todo.txt
        remaining_tasks = get_tasks(str(todo_file))
        remaining_descriptions = [t.description for t in remaining_tasks]
        
        assert "Active task" in remaining_descriptions
        assert "Another active task" in remaining_descriptions
        assert "Completed task one" not in remaining_descriptions
        assert "Completed task two" not in remaining_descriptions
        
        # Check that completed tasks are in done.txt
        assert done_file.exists()
        done_content = done_file.read_text()
        assert "Completed task one" in done_content
        assert "Completed task two" in done_content
    
    def test_archive_adds_done_tag_with_date(self, tmp_path, mocked_today):
        """Archived tasks should get @done(YYYY-MM-DD) tag."""
        todo_content = """###---todo---###
x 1 Completed task
###---todo end---###"""
        
        todo_file = tmp_path / "todo.txt"
        todo_file.write_text(todo_content)
        
        done_file = tmp_path / "done.txt"
        process_tasks(str(todo_file), archive_path=str(done_file))
        
        done_content = done_file.read_text()
        expected_tag = f"@done({mocked_today.strftime('%Y-%m-%d')})"
        assert expected_tag in done_content
    
    def test_archive_preserves_task_hierarchy(self, tmp_path, mocked_today):
        """When archiving a completed parent, children should be archived too."""
        todo_content = """###---todo---###
x 1 Completed Project
    1.1 Child task one
    1.2 Child task two
        1.2.1 Grandchild
###---todo end---###"""
        
        todo_file = tmp_path / "todo.txt"
        todo_file.write_text(todo_content)
        
        done_file = tmp_path / "done.txt"
        process_tasks(str(todo_file), archive_path=str(done_file))
        
        # All should be archived
        done_content = done_file.read_text()
        assert "Completed Project" in done_content
        assert "Child task one" in done_content
        assert "Child task two" in done_content
        assert "Grandchild" in done_content
        
        # None should remain in todo
        remaining_tasks = get_tasks(str(todo_file))
        assert len(remaining_tasks) == 0
    
    def test_configurable_archive_path(self, tmp_path, mocked_today):
        """Archive path should be configurable via default values."""
        todo_content = """###---todo---###
x 1 Completed task
###---todo end---###
###---default values---###
archive_path: ~/custom_done.txt
###---default values end---###"""
        
        todo_file = tmp_path / "todo.txt"
        todo_file.write_text(todo_content)
        
        # Process should use the configured path
        process_tasks(str(todo_file))
        
        # Task should be gone from todo
        remaining_tasks = get_tasks(str(todo_file))
        assert len(remaining_tasks) == 0


class TestNoTaskProcessor:
    """Test segregation of @@no tasks to dedicated section"""
    
    def test_no_tasks_move_to_no_section(self, todo_file_factory, mocked_today):
        """Tasks with @@no virtual tag should move to ###---no---### section."""
        content = """###---todo---###
1 Regular task
2 Task I won't do @@no
3 Another regular task
4 Also won't do this @@no
###---todo end---###"""
        
        todo_file = todo_file_factory(content)
        process_tasks(str(todo_file))
        
        # Check that @@no tasks are in no section
        processed_content = todo_file.read_text()
        assert "###---no---###" in processed_content
        assert "###---no end---###" in processed_content
        
        # Parse tasks to check distribution
        tasks = get_tasks(str(todo_file))
        regular_tasks = [t for t in tasks if "@@no" not in t.virtual_tags]
        no_tasks = [t for t in tasks if "@@no" in t.virtual_tags]
        
        assert len(regular_tasks) == 2
        assert len(no_tasks) == 2
        
        regular_descriptions = [t.description for t in regular_tasks]
        assert "Regular task" in regular_descriptions
        assert "Another regular task" in regular_descriptions
    
    def test_no_tasks_delete_associated_ghosts(self, todo_file_factory, mocked_today):
        """When a task is marked @@no, its associated ghost should be deleted."""
        content = """###---todo---###
1 Daily standup @@no
###---todo end---###
###---ghosts---###
Daily standup r:freq=daily @@ghost
###---ghosts end---###"""
        
        todo_file = todo_file_factory(content)
        process_tasks(str(todo_file))
        
        # Ghost should be deleted
        tasks = get_tasks(str(todo_file))
        ghost_tasks = [t for t in tasks if t.is_ghost]
        assert len(ghost_tasks) == 0
        
        # Regular task should be in no section
        no_tasks = [t for t in tasks if "@@no" in t.virtual_tags]
        assert len(no_tasks) == 1
        assert "Daily standup" in no_tasks[0].description
    
    def test_no_tasks_maintain_numbers(self, todo_file_factory, mocked_today):
        """@@no tasks should maintain their task numbers in the no section."""
        content = """###---todo---###
1 Keep this task
2 Don't want this @@no
3 Keep this too
###---todo end---###"""
        
        todo_file = todo_file_factory(content)
        process_tasks(str(todo_file))
        
        tasks = get_tasks(str(todo_file))
        no_task = next(t for t in tasks if "@@no" in t.virtual_tags)
        assert no_task.number == 2


class TestGhostVirtualTags:
    """Test that all ghost section tasks automatically get @@ghost virtual tag"""
    
    def test_ghost_section_tasks_get_ghost_tag(self, todo_file_factory, mocked_today):
        """All tasks in ###---ghosts---### section should automatically get @@ghost virtual tag."""
        content = """###---todo---###
1 Regular task
###---todo end---###
###---ghosts---###
Daily review r:freq=daily
Weekly planning r:freq=weekly
    - Plan sprint
    - Review goals
###---ghosts end---###"""
        
        todo_file = todo_file_factory(content)
        tasks = get_tasks(str(todo_file))
        
        ghost_tasks = [t for t in tasks if t.is_ghost]
        
        # All ghost tasks should have @@ghost virtual tag
        for ghost_task in ghost_tasks:
            assert "@@ghost" in ghost_task.virtual_tags, \
                f"Ghost task '{ghost_task.description}' should have @@ghost tag"
        
        # Should have 4 ghost tasks: Daily review, Weekly planning, Plan sprint, Review goals
        assert len(ghost_tasks) == 4
    
    def test_regular_tasks_dont_get_ghost_tag(self, todo_file_factory, mocked_today):
        """Regular tasks should not get @@ghost virtual tag."""
        content = """###---todo---###
1 Regular task
2 Another task
###---todo end---###"""
        
        todo_file = todo_file_factory(content)
        tasks = get_tasks(str(todo_file))
        
        for task in tasks:
            if not task.is_ghost:
                assert "@@ghost" not in task.virtual_tags, \
                    f"Regular task '{task.description}' should not have @@ghost tag"


class TestSectionManagement:
    """Test enhanced multi-section file management"""
    
    def test_missing_sections_created_automatically(self, tmp_path, mocked_today):
        """Missing sections should be created automatically when needed."""
        todo_content = """###---todo---###
1 Regular task
x 2 Completed task
3 Unwanted task @@no
###---todo end---###"""
        
        todo_file = tmp_path / "todo.txt"
        todo_file.write_text(todo_content)
        
        process_tasks(str(todo_file))
        
        final_content = todo_file.read_text()
        
        # Should have created missing sections
        assert "###---ghosts---###" in final_content
        assert "###---ghosts end---###" in final_content
        assert "###---no---###" in final_content  
        assert "###---no end---###" in final_content
    
    def test_section_order_maintained(self, todo_file_factory, mocked_today):
        """Sections should be written in consistent order."""
        content = """###---todo---###
1 Task
###---todo end---###"""
        
        todo_file = todo_file_factory(content)
        process_tasks(str(todo_file))
        
        final_content = todo_file.read_text()
        
        # Find positions of each section
        todo_pos = final_content.find("###---todo---###")
        ghosts_pos = final_content.find("###---ghosts---###")
        no_pos = final_content.find("###---no---###")
        
        # Should be in order: todo, ghosts, no
        assert todo_pos < ghosts_pos
        # no section may not exist if no @@no tasks


class TestDirectProcessorFunctionality:
    """Test processors directly for precise behavior verification"""
    
    def test_archive_processor_directly(self, tmp_path):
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
        assert "Completed task" in archive_content
        assert "@work" in archive_content
        
        # Should have @done tag
        today = date.today()
        expected_tag = f"@done({today.strftime('%Y-%m-%d')})"
        assert expected_tag in archive_content
    
    def test_no_task_processor_directly(self):
        """Test NoTaskProcessor in isolation."""
        # Create task with @@no virtual tag
        no_task = create_task_with_defaults(
            description="Don't want this",
            virtual_tags=["@@no"],
            number=5
        )
        
        regular_task = create_task_with_defaults(
            description="Keep this",
            number=6
        )
        
        processor = NoTaskProcessor()
        processor.process([no_task, regular_task])
        
        # @@no task should be marked for no section
        # (Implementation will define how this works)
        assert "@@no" in no_task.virtual_tags


if __name__ == "__main__":
    pytest.main([__file__, "-xvs"])
'''
    
    filepath = "tests/test_segregation_archiving.py"
    with open(filepath, 'w') as f:
        f.write(test_content)
    
    print(f"✅ Created comprehensive test suite: {filepath}")

def create_archive_processor_stub():
    """Add ArchiveProcessor to processor.py"""
    
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Add the ArchiveProcessor class
    archive_processor_code = '''
class ArchiveProcessor:
    """
    Moves completed tasks to done.txt during processing.
    Removes them from the active task list.
    """
    
    def __init__(self, archive_path="~/done.txt"):
        self.archive_path = os.path.expanduser(archive_path)
    
    def process(self, tasks: List[Task]) -> List[Task]:
        """
        1. Identify completed tasks (x prefix)
        2. Add @done(YYYY-MM-DD) tag
        3. Append to done.txt (create if needed)
        4. Remove from active tasks list
        5. Return remaining tasks
        """
        logger.info("Processing task archiving...")
        
        completed_tasks = [t for t in tasks if t.is_completed]
        remaining_tasks = [t for t in tasks if not t.is_completed]
        
        if completed_tasks:
            self._archive_tasks(completed_tasks)
            logger.info(f"Archived {len(completed_tasks)} completed tasks")
        
        return remaining_tasks
    
    def _archive_tasks(self, completed_tasks: List[Task]):
        """Archive completed tasks to done.txt file."""
        today = date.today()
        done_tag = f"@done({today.strftime('%Y-%m-%d')})"
        
        # Prepare archive entries
        archive_lines = []
        
        for task in completed_tasks:
            # Add done tag if not present
            if not any(done_tag in str(tag) for tag in task.tags):
                task.tags.append(done_tag)
            
            # Format for archive (keep original format but ensure completion)
            archive_line = task.raw_line
            if not archive_line.startswith('x '):
                archive_line = 'x ' + archive_line
            
            archive_lines.append(archive_line)
        
        # Append to archive file
        os.makedirs(os.path.dirname(self.archive_path), exist_ok=True)
        with open(self.archive_path, 'a', encoding='utf-8') as f:
            for line in archive_lines:
                f.write(line + '\\n')

class NoTaskProcessor:
    """
    Segregates @@no tasks to dedicated ###---no---### section.
    Deletes associated ghost tasks when task marked @@no.
    """
    
    def process(self, tasks: List[Task]):
        """
        1. Identify @@no tasks
        2. Mark for no section (implementation detail)
        3. Delete associated ghost tasks
        4. Maintain task numbers
        """
        logger.info("Processing @@no task segregation...")
        
        no_tasks = [t for t in tasks if "@@no" in t.virtual_tags]
        
        if no_tasks:
            self._segregate_no_tasks(no_tasks)
            self._delete_associated_ghosts(tasks, no_tasks)
    
    def _segregate_no_tasks(self, no_tasks: List[Task]):
        """Mark @@no tasks for segregation to no section."""
        # This will be handled by the section writing logic in core.py
        for task in no_tasks:
            task.is_no_task = True  # Custom flag for section assignment
            logger.debug(f"Marked for no section: {task.description}")
    
    def _delete_associated_ghosts(self, all_tasks: List[Task], no_tasks: List[Task]):
        """Delete ghost tasks that match @@no task descriptions."""
        no_descriptions = {task.description for task in no_tasks}
        
        ghosts_to_remove = [
            t for t in all_tasks 
            if t.is_ghost and any(desc in t.description for desc in no_descriptions)
        ]
        
        for ghost in ghosts_to_remove:
            all_tasks.remove(ghost)
            logger.debug(f"Deleted associated ghost: {ghost.description}")

'''
    
    # Add before existing processors
    if 'class AliasProcessor:' in content:
        content = content.replace('class AliasProcessor:', archive_processor_code + 'class AliasProcessor:')
    else:
        content += archive_processor_code
    
    with open(processor_file, 'w') as f:
        f.write(content)
    
    print("✅ Added ArchiveProcessor and NoTaskProcessor to processor.py")

def enhance_core_for_multi_section():
    """Update core.py to handle multiple sections and new processors"""
    
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Add new processor imports
    if 'from otm.processor import' in content:
        import_line = content.find('from otm.processor import')
        import_end = content.find('\n', import_line)
        current_import = content[import_line:import_end]
        
        if 'ArchiveProcessor' not in current_import:
            new_import = current_import.rstrip() + ', ArchiveProcessor, NoTaskProcessor'
            content = content.replace(current_import, new_import)
    
    # Add processors to pipeline (ArchiveProcessor should run last)
    if 'processors = [' in content:
        # Find the StatusProcessor line and add after it
        if 'StatusProcessor()' in content:
            content = content.replace(
                'StatusProcessor()',
                'StatusProcessor(),\n        ArchiveProcessor(config.defaults_config.get("archive_path", "~/done.txt")),\n        NoTaskProcessor()'
            )
    
    # Add is_no_task flag handling to Task filtering
    # We'll need to update the task filtering logic later
    
    with open(core_file, 'w') as f:
        f.write(content)
    
    print("✅ Enhanced core.py for multi-section processing")

def add_is_no_task_flag_to_task():
    """Add is_no_task flag to Task class"""
    
    task_file = "src/otm/task.py"
    
    with open(task_file, 'r') as f:
        content = f.read()
    
    # Add is_no_task flag to the Task dataclass
    if 'is_constructor: bool = False' in content:
        content = content.replace(
            'is_constructor: bool = False',
            'is_constructor: bool = False\n    is_no_task: bool = False'
        )
        
        with open(task_file, 'w') as f:
            f.write(content)
        
        print("✅ Added is_no_task flag to Task class")

def main():
    """Create Feature 7.3 implementation"""
    print("🚀 Creating Feature 7.3: Task Segregation & Archiving System...")
    
    create_segregation_archiving_tests()
    create_archive_processor_stub()
    enhance_core_for_multi_section()
    add_is_no_task_flag_to_task()
    
    print("🎉 Feature 7.3 test suite and stubs created!")
    print("\nNext steps:")
    print("1. Run failing tests: pytest tests/test_segregation_archiving.py -v")
    print("2. Implement ArchiveProcessor functionality")
    print("3. Implement NoTaskProcessor functionality") 
    print("4. Add multi-section writing to core.py")
    print("5. Ensure @@ghost virtual tags are added automatically")

if __name__ == "__main__":
    main()
    
    # Run the tests to see current state
    print("\n🧪 Running Feature 7.3 tests to see what needs implementation...")
    os.system("pytest tests/test_segregation_archiving.py -v")
