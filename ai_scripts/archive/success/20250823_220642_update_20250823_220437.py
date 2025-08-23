#!/usr/bin/env python3
"""
Create comprehensive test suite for Feature 7.2: Intelligent Project Management
- Cascade completion when parent marked complete
- @@project and @@child virtual tags
- Recursive project recurrence for ghost tasks
"""
import os
import re

def create_project_management_tests():
    """Create the complete test suite for Feature 7.2"""
    
    test_content = '''"""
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
            assert expected_tag in task.tags or any(expected_tag in tag for tag in task.tags), \
                f"Task '{task.description}' should have {expected_tag} tag"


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
'''
    
    filepath = "tests/test_project_management.py"
    with open(filepath, 'w') as f:
        f.write(test_content)
    
    print(f"✅ Created comprehensive test suite: {filepath}")

def create_cascade_completion_processor_stub():
    """Add the CascadeCompletionProcessor class stub to processor.py"""
    
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Add the new processor class before the existing processors
    cascade_processor_code = '''
class CascadeCompletionProcessor:
    """
    When parent marked complete, cascade to all descendants.
    Adds @completed(YYYY-MM-DD) tag to cascaded completions.
    """
    
    def process(self, tasks: List[Task]):
        """Process tasks to cascade completion from parents to children."""
        logger.info("Processing cascade completions...")
        
        today = date.today()
        completion_tag = f"@completed({today.strftime('%Y-%m-%d')})"
        
        for task in tasks:
            if task.is_completed and task.children:
                # Cascade completion to all descendants
                self._cascade_completion(task, completion_tag)
    
    def _cascade_completion(self, parent_task: Task, completion_tag: str):
        """Recursively complete all children and add completion tag."""
        for child in parent_task.children:
            if not child.is_completed:
                child.is_completed = True
                if completion_tag not in child.tags:
                    child.tags.append(completion_tag)
                logger.debug(f"Cascaded completion to: {child.description}")
            
            # Recursively complete grandchildren
            if child.children:
                self._cascade_completion(child, completion_tag)

'''
    
    # Insert the new class after the imports but before existing processor classes
    if 'class AliasProcessor:' in content:
        content = content.replace('class AliasProcessor:', cascade_processor_code + 'class AliasProcessor:')
    else:
        # Fallback: add at the end
        content += cascade_processor_code
    
    with open(processor_file, 'w') as f:
        f.write(content)
    
    print("✅ Added CascadeCompletionProcessor stub to processor.py")

def update_core_to_use_cascade_processor():
    """Update core.py to include CascadeCompletionProcessor in the pipeline"""
    
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Add import
    if 'from otm.processor import' in content:
        content = content.replace(
            'from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor',
            'from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor, CascadeCompletionProcessor'
        )
    
    # Add to processor pipeline
    if 'processors = [' in content:
        processor_pipeline_pattern = r'(processors = \[.*?StatusProcessor\(\))'
        replacement = r'\1,\n        CascadeCompletionProcessor()  # Feature 7.2: Cascade completion'
        
        content = re.sub(processor_pipeline_pattern, replacement, content, flags=re.DOTALL)
    
    with open(core_file, 'w') as f:
        f.write(content)
    
    print("✅ Updated core.py to include CascadeCompletionProcessor")

def main():
    """Create the complete Feature 7.2 test suite and basic implementation stubs"""
    print("🚀 Creating Feature 7.2: Intelligent Project Management tests...")
    
    create_project_management_tests()
    create_cascade_completion_processor_stub() 
    update_core_to_use_cascade_processor()
    
    print("🎉 Feature 7.2 test suite created!")
    print("\nNext steps:")
    print("1. Run failing tests: pytest tests/test_project_management.py -xvs")
    print("2. Implement CascadeCompletionProcessor functionality") 
    print("3. Enhance ProjectProcessor for @@project/@@child tags")
    print("4. Update RecurrenceProcessor for recursive spawning")

if __name__ == "__main__":
    main()
    
    # Run the tests to see current failures
    print("\n🧪 Running new tests to see what needs implementation...")
    os.system("pytest tests/test_project_management.py -v")
