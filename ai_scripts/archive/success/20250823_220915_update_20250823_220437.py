#!/usr/bin/env python3
"""
Debug and fix Feature 7.2 implementation issues
"""
import os

def debug_processor_file():
    """Check what's actually in the processor.py file"""
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Check if our changes actually took effect
    if 'class CascadeCompletionProcessor:' in content:
        print("✅ CascadeCompletionProcessor exists")
        
        # Check the process method
        if '@completed(' in content:
            print("✅ Completion tag logic exists")
        else:
            print("❌ Completion tag logic missing")
    else:
        print("❌ CascadeCompletionProcessor missing")
    
    # Check ProjectProcessor
    if '@@project' in content:
        print("✅ @@project logic exists")
    else:
        print("❌ @@project logic missing")
        
    if '@@child' in content:
        print("✅ @@child logic exists")  
    else:
        print("❌ @@child logic missing")

def fix_project_processor_properly():
    """Completely rewrite the ProjectProcessor with the enhanced functionality"""
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Find the exact ProjectProcessor class and replace it entirely
    project_processor_start = content.find('class ProjectProcessor:')
    if project_processor_start == -1:
        print("❌ ProjectProcessor not found")
        return
    
    # Find the end of the class (next class or end of file)
    next_class_pos = content.find('\nclass ', project_processor_start + 1)
    if next_class_pos == -1:
        next_class_pos = len(content)
    
    # Extract everything before and after the ProjectProcessor
    before = content[:project_processor_start]
    after = content[next_class_pos:]
    
    # Create the new enhanced ProjectProcessor
    new_project_processor = '''class ProjectProcessor:
    def process(self, tasks: List[Task]):
        for task in tasks:
            # Original blocked/blocking logic
            if task.children and any(not c.is_completed for c in task.children):
                if "@@blocked" not in task.virtual_tags: 
                    task.virtual_tags.append("@@blocked")
            if task.parent and not task.is_completed and not task.parent.is_constructor:
                if "@@blocking" not in task.virtual_tags: 
                    task.virtual_tags.append("@@blocking")
            
            # Feature 7.2: Add @@project virtual tag to parents with children
            if task.children:
                if "@@project" not in task.virtual_tags:
                    task.virtual_tags.append("@@project")
                    logger.debug(f"Added @@project tag to: {task.description}")
            
            # Feature 7.2: Add @@child virtual tag to children (except constructor children)
            if task.parent and not task.parent.is_constructor:
                if "@@child" not in task.virtual_tags:
                    task.virtual_tags.append("@@child")
                    logger.debug(f"Added @@child tag to: {task.description}")
'''
    
    # Reconstruct the file
    new_content = before + new_project_processor + after
    
    with open(processor_file, 'w') as f:
        f.write(new_content)
    
    print("✅ Completely rewrote ProjectProcessor with enhanced functionality")

def fix_cascade_processor_date_issue():
    """Fix the CascadeCompletionProcessor to work with mocked dates"""
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Find and replace the CascadeCompletionProcessor entirely
    cascade_start = content.find('class CascadeCompletionProcessor:')
    if cascade_start == -1:
        print("❌ CascadeCompletionProcessor not found")
        return
    
    # Find the end of the class
    next_class_pos = content.find('\nclass ', cascade_start + 1)
    if next_class_pos == -1:
        next_class_pos = len(content)
    
    # Extract everything before and after
    before = content[:cascade_start]
    after = content[next_class_pos:]
    
    # Create new CascadeCompletionProcessor that works with mocked dates
    new_cascade_processor = '''class CascadeCompletionProcessor:
    """
    When parent marked complete, cascade to all descendants.
    Adds @completed(YYYY-MM-DD) tag to cascaded completions.
    """
    
    def process(self, tasks: List[Task]):
        """Process tasks to cascade completion from parents to children."""
        logger.info("Processing cascade completions...")
        
        # Use date.today() which should be mocked in tests
        today = date.today()
        completion_tag = f"@completed({today.strftime('%Y-%m-%d')})"
        logger.debug(f"Using completion tag: {completion_tag}")
        
        for task in tasks:
            if task.is_completed and task.children:
                logger.debug(f"Processing completed parent: {task.description}")
                
                # Add completion tag to parent if missing
                if not any(completion_tag in str(tag) for tag in task.tags):
                    task.tags.append(completion_tag)
                    logger.debug(f"Added completion tag to parent: {task.description}")
                
                # Cascade completion to all descendants
                self._cascade_completion(task, completion_tag)
    
    def _cascade_completion(self, parent_task: Task, completion_tag: str):
        """Recursively complete all children and add completion tag."""
        for child in parent_task.children:
            if not child.is_completed:
                child.is_completed = True
                child.tags.append(completion_tag)
                logger.debug(f"Cascaded completion to: {child.description}")
            elif not any(completion_tag in str(tag) for tag in child.tags):
                # Already completed but missing tag
                child.tags.append(completion_tag)
                logger.debug(f"Added completion tag to already completed: {child.description}")
            
            # Recursively handle grandchildren
            if child.children:
                self._cascade_completion(child, completion_tag)

'''
    
    # Reconstruct the file
    new_content = before + new_cascade_processor + after
    
    with open(processor_file, 'w') as f:
        f.write(new_content)
    
    print("✅ Completely rewrote CascadeCompletionProcessor with better logging and date handling")

def verify_core_integration():
    """Make sure the processors are in the pipeline and properly imported"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Check imports
    if 'CascadeCompletionProcessor' not in content:
        print("❌ CascadeCompletionProcessor not imported")
        # Add the import
        import_line = 'from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor'
        if import_line in content:
            new_import = 'from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor, CascadeCompletionProcessor'
            content = content.replace(import_line, new_import)
            print("✅ Added CascadeCompletionProcessor import")
    
    # Check if it's in the processors list
    if 'CascadeCompletionProcessor()' not in content:
        print("❌ CascadeCompletionProcessor not in pipeline")
        # Add it after ProjectProcessor
        if 'ProjectProcessor(),' in content:
            content = content.replace(
                'ProjectProcessor(),',
                'ProjectProcessor(),\n        CascadeCompletionProcessor(),  # Feature 7.2'
            )
            print("✅ Added CascadeCompletionProcessor to pipeline")
    
    with open(core_file, 'w') as f:
        f.write(content)

def main():
    """Debug and fix all the issues"""
    print("🔍 Debugging Feature 7.2 implementation...")
    
    debug_processor_file()
    fix_project_processor_properly()
    fix_cascade_processor_date_issue()
    verify_core_integration()
    
    print("🎉 All fixes applied!")

if __name__ == "__main__":
    main()
    
    # Test the fixes with verbose output
    print("\n🧪 Testing fixes with debug output...")
    os.system("pytest tests/test_project_management.py::TestProjectVirtualTags::test_parent_gets_project_virtual_tag -xvs")
