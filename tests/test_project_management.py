"""
Tests for Feature 7.2: Intelligent Project Management
- CascadeCompletionProcessor: Parent completion cascades to children
- Enhanced ProjectProcessor: @@project and @@child virtual tags  
- Recursive ghost spawning: Project ghosts spawn complete structure
"""
import pytest
from datetime import date, timedelta
from otm.core import process_tasks, get_tasks
from otm.processor import CascadeCompletionProcessor, ProjectProcessor
from otm.task import Task
from tests.test_utils import (
    assert_task_has_attributes,
    create_task_with_defaults,
    assert_file_has_section
)

class TestCascadeCompletion:
    """Test cascade completion functionality"""
    
    def test_parent_completion_cascades_to_children(self, todo_file_factory, mocked_today):
        """When a parent task is marked complete, all children should auto-complete."""
        content = """###---todo---###
1 Project Alpha
    1.1 Design phase
    1.2 Implementation phase
        1.2.1 Backend work
        1.2.2 Frontend work
    1.3 Testing phase
###---todo end---###"""
        
        todo_file = todo_file_factory(content)
        
        # Mark the parent task as complete by adding 'x ' prefix
        with open(todo_file, 'r') as f:
            current_content = f.read()
        
        # Simulate user marking parent complete
        updated_content = current_content.replace('1 Project Alpha', 'x 1 Project Alpha')
        
        with open(todo_file, 'w') as f:
            f.write(updated_content)
        
        # Process the file
        process_tasks(str(todo_file))
        
        # All tasks should now be completed
        tasks = get_tasks(str(todo_file))
        project_alpha = next(t for t in tasks if "Project Alpha" in t.description)
        
        assert project_alpha.is_completed == True
        
        # All children and grandchildren should be completed
        for child in project_alpha.children:
            assert child.is_completed == True, f"Child '{child.description}' should be completed"
            
            # Check grandchildren too
            for grandchild in child.children:
                assert grandchild.is_completed == True, f"Grandchild '{grandchild.description}' should be completed"
    
    def test_cascade_completion_adds_completed_tag(self, todo_file_factory, mocked_today):
        """Cascade completion should add @completed(YYYY-MM-DD) tag to all completed tasks."""
        content = """###---todo---###
x 1 Completed Project
    1.1 Child task
    1.2 Another child
###---todo end---###"""
        
        todo_file = todo_file_factory(content)
        process_tasks(str(todo_file))
        
        tasks = get_tasks(str(todo_file))
        completed_tasks = [t for t in tasks if t.is_completed]
        
        # All completed tasks should have @completed tag with today's date
        expected_tag = f"@completed({mocked_today.strftime('%Y-%m-%d')})"
        
        for task in completed_tasks:
            assert expected_tag in task.tags or any(expected_tag in tag for tag in task.tags),                 f"Task '{task.description}' should have {expected_tag} tag"


class TestProjectVirtualTags:
    """Test @@project and @@child virtual tag assignment"""
    
    def test_parent_gets_project_virtual_tag(self, todo_file_factory, mocked_today):
        """Tasks with children should get @@project virtual tag."""
        content = """###---todo---###
1 Main Project
    1.1 Subtask one
    1.2 Subtask two
2 Standalone task
###---todo end---###"""
        
        todo_file = todo_file_factory(content)
        tasks = get_tasks(str(todo_file))
        
        main_project = next(t for t in tasks if "Main Project" in t.description)
        standalone = next(t for t in tasks if "Standalone task" in t.description)
        
        assert "@@project" in main_project.virtual_tags
        assert "@@project" not in standalone.virtual_tags
    
    def test_children_get_child_virtual_tag(self, todo_file_factory, mocked_today):
        """Tasks with parents should get @@child virtual tag (except constructors)."""
        content = """###---todo---###
1 Parent Task
    1.1 Child Task One
    1.2 Child Task Two
        1.2.1 Grandchild
$ Constructor
    Constructor child
###---todo end---###"""
        
        todo_file = todo_file_factory(content)
        tasks = get_tasks(str(todo_file))
        
        child_one = next(t for t in tasks if "Child Task One" in t.description)
        child_two = next(t for t in tasks if "Child Task Two" in t.description)
        grandchild = next(t for t in tasks if "Grandchild" in t.description)
        constructor_child = next(t for t in tasks if "Constructor child" in t.description)
        
        assert "@@child" in child_one.virtual_tags
        assert "@@child" in child_two.virtual_tags
        assert "@@child" in grandchild.virtual_tags
        
        # Constructor children should NOT get @@child tag
        assert "@@child" not in constructor_child.virtual_tags


class TestDirectProcessorFunctionality:
    """Test processors directly for precise behavior verification"""
    
    def test_cascade_completion_processor_directly(self):
        """Test CascadeCompletionProcessor in isolation."""
        # Create a parent with children
        parent = create_task_with_defaults(
            description="Parent task",
            is_completed=True,  # Newly completed
            number=1
        )
        
        child1 = create_task_with_defaults(
            description="Child 1", 
            parent=parent,
            number=2
        )
        
        child2 = create_task_with_defaults(
            description="Child 2",
            parent=parent, 
            number=3
        )
        
        parent.children = [child1, child2]
        
        # Process with CascadeCompletionProcessor
        processor = CascadeCompletionProcessor()
        processor.process([parent, child1, child2])
        
        # Children should now be completed
        assert child1.is_completed == True
        assert child2.is_completed == True
        
        # Children should have completion tags
        today_tag = f"@completed({date.today().strftime('%Y-%m-%d')})"
        assert today_tag in child1.tags
        assert today_tag in child2.tags


if __name__ == "__main__":
    pytest.main([__file__, "-xvs"])
