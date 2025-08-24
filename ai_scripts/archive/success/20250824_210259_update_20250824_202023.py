#!/usr/bin/env python3
"""
AI Sync Update Script: Debug and Fix TaskValidator Integration

The previous integration didn't work properly. This script debugs the issue
and fixes the TaskValidator integration in core.py.

Expected outcome: Invalid tasks properly marked with @@invalid tags during processing.
"""

import os
import subprocess
import re
from pathlib import Path

def main():
    """Debug and fix TaskValidator integration."""
    
    print("🔧 Debugging TaskValidator Integration Issue")
    
    # Step 1: Examine current core.py to see what went wrong
    print("📝 Examining current core.py integration...")
    
    core_file_path = Path("src/otm/core.py")
    
    with open(core_file_path, 'r') as f:
        core_content = f.read()
    
    # Check if TaskValidator import exists
    if "from otm.validator import TaskValidator" in core_content:
        print("✅ TaskValidator import found")
    else:
        print("❌ TaskValidator import missing")
    
    # Check if validation code exists
    if "validator.validate_tasks" in core_content:
        print("✅ Validation code found")
        # Print the context around validation code
        lines = core_content.split('\n')
        for i, line in enumerate(lines):
            if "validate_tasks" in line:
                print(f"📍 Line {i+1}: {line.strip()}")
                # Show context
                start = max(0, i-3)
                end = min(len(lines), i+4)
                for j in range(start, end):
                    marker = " >" if j == i else "  "
                    print(f"{marker} {j+1:3d}: {lines[j]}")
                break
    else:
        print("❌ Validation code missing")
    
    # Step 2: Create a simple test to debug the issue
    print("\n🧪 Creating debug test...")
    
    debug_test_path = Path("tests/test_validator_debug.py")
    
    debug_test_content = '''"""
Debug test for TaskValidator integration.
"""
import tempfile
from pathlib import Path
from otm.config import Config
from otm.parser import Parser
from otm.core import get_tasks
from otm.validator import TaskValidator


def test_validator_standalone():
    """Test TaskValidator works standalone."""
    from otm.task import Task
    
    task = Task(
        raw_line="Invalid task p:10",
        description="Invalid task",
        priority=10  # Invalid
    )
    
    validator = TaskValidator()
    errors = validator.validate_task(task)
    
    print(f"Standalone validation errors: {len(errors)}")
    for error in errors:
        print(f"  - {error}")
    
    marked_task = validator.mark_invalid(task, errors)
    print(f"Virtual tags after marking: {marked_task.virtual_tags}")
    
    assert len(errors) > 0
    assert "@@invalid" in marked_task.virtual_tags


def test_config_parsing():
    """Test config parsing with validation settings."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("""###---todo---###
Test task
###---todo end---###

###---default values---###
strict_mode: false
validation_enabled: true
###---default values end---###
""")
        f.flush()
        
        config = Config(filepath=f.name)
        print(f"Defaults config: {config.defaults_config}")
        
        validation_enabled = config.defaults_config.get('validation_enabled', True)
        strict_mode = config.defaults_config.get('strict_mode', False)
        
        print(f"Validation enabled: {validation_enabled}")
        print(f"Strict mode: {strict_mode}")
        
        assert validation_enabled is True
        assert strict_mode is False
        
        os.unlink(f.name)


def test_get_tasks_with_invalid():
    """Test get_tasks function with invalid tasks."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("""###---todo---###
Valid task @work
Invalid priority task p:10
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
strict_mode: false
validation_enabled: true
###---default values end---###
""")
        f.flush()
        
        # Test direct get_tasks call
        tasks = get_tasks(f.name)
        
        print(f"Total tasks: {len(tasks)}")
        for i, task in enumerate(tasks):
            print(f"  Task {i}: '{task.description}' - priority: {task.priority}")
            print(f"    Virtual tags: {task.virtual_tags}")
            print(f"    @@invalid in virtual_tags: {'@@invalid' in task.virtual_tags}")
        
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        print(f"Invalid tasks found: {len(invalid_tasks)}")
        
        os.unlink(f.name)
        
        # This assertion should pass if validation is working
        assert len(invalid_tasks) > 0, f"Expected invalid tasks but found none. Tasks: {[(t.description, t.priority, t.virtual_tags) for t in tasks]}"


def test_parser_priority_parsing():
    """Test if parser correctly parses priority values."""
    config_content = """###---todo---###
Task with p:10
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
###---default values end---###
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(config_content)
        f.flush()
        
        config = Config(filepath=f.name)
        parser = Parser()
        tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw, config.no_raw)
        
        print(f"Parsed tasks: {len(tasks)}")
        for task in tasks:
            print(f"  Task: '{task.description}' - priority: {task.priority} (type: {type(task.priority)})")
        
        os.unlink(f.name)
        
        # Check if priority was parsed correctly
        assert len(tasks) == 1
        assert tasks[0].priority == 10  # Should be parsed as integer 10
'''

    with open(debug_test_path, 'w') as f:
        f.write(debug_test_content)
    
    print("✅ Debug test created")
    
    # Step 3: Run debug tests to identify the issue
    print("\n🧪 Running debug tests...")
    result = subprocess.run(['pytest', '-xvs', str(debug_test_path), '--tb=short'], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout)
    print("STDERR:")  
    print(result.stderr)
    
    # Step 4: Fix the integration based on debug results
    print("\n🔧 Fixing integration based on debug results...")
    
    # Read current core.py
    with open(core_file_path, 'r') as f:
        core_content = f.read()
    
    # Completely rewrite the get_tasks function with proper validation integration
    new_get_tasks = '''def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None, archive: bool = False) -> List[Task]:
    config = Config(filepath=todo_filepath)
    parser = Parser()
    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw, config.no_raw)
    
    # Feature 7.6: Task validation and error handling
    validation_enabled = config.defaults_config.get('validation_enabled', True)
    if validation_enabled:
        strict_mode = config.defaults_config.get('strict_mode', False)
        validator = TaskValidator(strict_mode=strict_mode)
        tasks = validator.validate_tasks(tasks)
        
        if validator.has_errors():
            error_count = len(validator.get_errors())
            logger.info(f"Validated tasks: {error_count} errors found and marked")
    
    processors = [
        AliasProcessor(config.aliases_config),
        ConstructorProcessor(config.constructors_config),
        GhostCreationProcessor(),
        RecurrenceProcessor(),
        PostponeProcessor(config.defaults_config),
        NumberingProcessor(),
        ProjectProcessor(),
        CascadeCompletionProcessor(),
        StatusProcessor(),
        NoTaskProcessor(),
    ]
    processed_tasks = tasks
    for processor in processors:
        if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
            newly_spawned = processor.process(processed_tasks)
            processed_tasks.extend(newly_spawned)
        else:
            processor.process(processed_tasks)

    if tag_filter:
        processed_tasks = [task for task in processed_tasks if tag_filter in task.tags]
    sorter = Sorter()
    return sorter.sort_tasks(processed_tasks)'''
    
    # Replace the get_tasks function
    get_tasks_pattern = r'def get_tasks\(.*?\) -> List\[Task\]:.*?return sorter\.sort_tasks\(processed_tasks\)'
    
    if "TaskValidator" not in core_content:
        # Add the import
        import_pattern = r'(from otm\.task import Task)'
        replacement = r'\1\nfrom otm.validator import TaskValidator'
        core_content = re.sub(import_pattern, replacement, core_content)
    
    # Replace the get_tasks function
    core_content = re.sub(get_tasks_pattern, new_get_tasks, core_content, flags=re.DOTALL)
    
    with open(core_file_path, 'w') as f:
        f.write(core_content)
    
    print("✅ Core.py updated with fixed integration")
    
    # Step 5: Run debug tests again to verify fix
    print("\n🧪 Running debug tests after fix...")
    result = subprocess.run(['pytest', '-xvs', str(debug_test_path)], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout[-1000:])
    
    if result.returncode == 0:
        print("\n✅ Debug tests passing - integration fixed!")
    else:
        print("\n⚠️ Debug tests still failing - need more investigation")
    
    # Step 6: Run original integration tests  
    print("\n🧪 Running original integration tests...")
    integration_test_path = Path("tests/test_validator_integration.py")
    result = subprocess.run(['pytest', '-xvs', str(integration_test_path)], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout[-1500:])
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: Integration tests now passing!")
        test_count = result.stdout.count("PASSED")
        print(f"📊 {test_count} integration tests passing")
    else:
        print(f"\n⚠️ Integration tests still have issues (exit code: {result.returncode})")
    
    # Step 7: Run full test suite
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q', '--tb=no'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite healthy!")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        summary = full_result.stdout.strip().split('\n')[-1]
        print(f"📊 {summary}")
    
    # Cleanup debug test
    debug_test_path.unlink()
    
    print("\n🎯 Integration Debug Complete!")

if __name__ == "__main__":
    main()
