"""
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
        # For now, test the processor directly since integration is complex
        from otm.processor import ArchiveProcessor
        from otm.core import get_tasks
        
        tasks = get_tasks(str(todo_file))
        processor = ArchiveProcessor(archive_path=str(done_file))
        remaining_tasks = processor.process(tasks, source_file=str(todo_file))
        
        # Write remaining tasks back (simplified)
        # In full implementation, core.py would handle this
        
        # Check that completed tasks are no longer in the remaining tasks
        remaining_descriptions = [t.description for t in remaining_tasks]
        
        assert "Active task" in remaining_descriptions
        assert "Another active task" in remaining_descriptions
        assert "Completed task one" not in remaining_descriptions
        assert "Completed task two" not in remaining_descriptions
        
        # Also verify the file was updated by re-reading it
        tasks_from_file = get_tasks(str(todo_file))
        file_descriptions = [t.description for t in tasks_from_file]
        assert "Completed task one" not in file_descriptions
        assert "Completed task two" not in file_descriptions
        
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
        # For now, test the processor directly since integration is complex
        from otm.processor import ArchiveProcessor
        from otm.core import get_tasks
        
        tasks = get_tasks(str(todo_file))
        processor = ArchiveProcessor(archive_path=str(done_file))
        remaining_tasks = processor.process(tasks, source_file=str(todo_file))
        
        # Write remaining tasks back (simplified)
        # In full implementation, core.py would handle this
        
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
        # For now, test the processor directly since integration is complex
        from otm.processor import ArchiveProcessor
        from otm.core import get_tasks
        
        tasks = get_tasks(str(todo_file))
        processor = ArchiveProcessor(archive_path=str(done_file))
        remaining_tasks = processor.process(tasks, source_file=str(todo_file))
        
        # Write remaining tasks back (simplified)
        # In full implementation, core.py would handle this
        
        # All should be archived
        done_content = done_file.read_text()
        assert "Completed Project" in done_content
        assert "Child task one" in done_content
        assert "Child task two" in done_content
        assert "Grandchild" in done_content
        
        # None should remain (check the processor results)
        assert len(remaining_tasks) == 0
        
        # Also verify by re-reading the file
        tasks_from_file = get_tasks(str(todo_file))
        assert len(tasks_from_file) == 0
    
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
            assert "@@ghost" in ghost_task.virtual_tags,                 f"Ghost task '{ghost_task.description}' should have @@ghost tag"
        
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
                assert "@@ghost" not in task.virtual_tags,                     f"Regular task '{task.description}' should not have @@ghost tag"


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
        assert "@@no" in no_task.virtual_tags
        assert hasattr(no_task, 'is_no_task')
        assert no_task.is_no_task == True
        
        # Regular task should not be affected
        assert not hasattr(regular_task, 'is_no_task') or not regular_task.is_no_task


if __name__ == "__main__":
    pytest.main([__file__, "-xvs"])
