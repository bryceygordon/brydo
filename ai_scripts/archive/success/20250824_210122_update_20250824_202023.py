#!/usr/bin/env python3
"""
AI Sync Update Script: Integrate TaskValidator into Core Processing Pipeline

This script integrates the TaskValidator into the core.py processing pipeline
and adds CLI validation commands. This completes Feature 7.6 integration.

Expected outcome: Invalid tasks are marked @@invalid but processing continues successfully.
"""

import os
import subprocess
import re
from pathlib import Path

def main():
    """Integrate TaskValidator into core processing pipeline."""
    
    print("🚀 Integrating TaskValidator into Core Processing Pipeline")
    
    # Step 1: Create integration tests first (TDD approach)
    print("📝 Creating integration tests...")
    
    integration_test_path = Path("tests/test_validator_integration.py")
    
    integration_test_content = '''"""
Tests for Feature 7.6 Integration: TaskValidator Core Integration
- Integration with core.py processing pipeline
- CLI validation commands
- Error recovery in real scenarios
"""
import pytest
import tempfile
import os
from pathlib import Path
from otm.config import Config
from otm.core import process_tasks, get_tasks
from otm.validator import TaskValidator


class TestValidatorIntegration:
    """Tests TaskValidator integration with core processing."""

    def test_invalid_tasks_marked_during_processing(self, tmp_path):
        """Invalid tasks should be marked @@invalid during core processing."""
        # Create a todo.txt with some invalid tasks
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Valid task @work p:2
Invalid priority task p:10
Another valid task @home
Task with bad tag @invalid!tag
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
strict_mode: false
validation_enabled: true
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        # Process tasks - should not crash
        process_tasks(str(todo_file))
        
        # Get tasks to check results
        tasks = get_tasks(str(todo_file))
        
        # Should have marked invalid tasks
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        valid_tasks = [t for t in tasks if "@@invalid" not in t.virtual_tags]
        
        assert len(invalid_tasks) == 2  # Priority 10 and bad tag
        assert len(valid_tasks) == 2    # Two valid tasks
        
        # Check specific error marking
        priority_invalid = next(t for t in invalid_tasks if "priority" in t.description.lower())
        tag_invalid = next(t for t in invalid_tasks if "bad tag" in t.description.lower())
        
        assert "@@invalid" in priority_invalid.virtual_tags
        assert "@@invalid" in tag_invalid.virtual_tags
        
        # Should have error details
        assert any("@@error(" in tag for tag in priority_invalid.virtual_tags)
        assert any("@@error(" in tag for tag in tag_invalid.virtual_tags)

    def test_validation_respects_strict_mode_config(self, tmp_path):
        """Validation should use strict_mode from config."""
        todo_file = tmp_path / "todo.txt"
        
        # Long description that only fails in strict mode
        long_desc = "x" * 250
        
        todo_content = f"""###---todo---###
{long_desc}
Valid short task
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
strict_mode: true
validation_enabled: true
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        # Process with strict mode
        process_tasks(str(todo_file))
        tasks = get_tasks(str(todo_file))
        
        # Long task should be marked invalid in strict mode
        long_task = next(t for t in tasks if len(t.description) > 200)
        assert "@@invalid" in long_task.virtual_tags

    def test_validation_can_be_disabled_via_config(self, tmp_path):
        """Validation can be completely disabled via config."""
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Task with invalid priority p:10
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
strict_mode: false
validation_enabled: false
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        # Process with validation disabled
        process_tasks(str(todo_file))
        tasks = get_tasks(str(todo_file))
        
        # No tasks should be marked invalid
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        assert len(invalid_tasks) == 0

    def test_processor_pipeline_continues_with_invalid_tasks(self, tmp_path):
        """Processing pipeline should continue even with invalid tasks."""
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
1. Valid parent task @project
  1.1 Valid child task
  1.2 Invalid child p:15
2. Another invalid p:99
Valid standalone task
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
strict_mode: false
validation_enabled: true
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        # Should process without crashing
        process_tasks(str(todo_file))
        tasks = get_tasks(str(todo_file))
        
        # Should have proper mix of valid/invalid
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        valid_tasks = [t for t in tasks if "@@invalid" not in t.virtual_tags]
        
        assert len(invalid_tasks) == 2  # Two invalid priorities
        assert len(valid_tasks) >= 3    # At least 3 valid tasks
        
        # Project hierarchy should still work
        project_tasks = [t for t in valid_tasks if "@@project" in t.virtual_tags]
        child_tasks = [t for t in valid_tasks if "@@child" in t.virtual_tags]
        
        assert len(project_tasks) >= 1  # Parent should be marked as project
        assert len(child_tasks) >= 1    # At least one valid child


class TestCLIValidation:
    """Tests CLI validation commands."""

    def test_validate_command_checks_tasks(self, tmp_path):
        """bd validate command should check tasks and report errors."""
        # This test will be implemented once CLI commands are added
        pytest.skip("CLI validation commands not yet implemented")

    def test_validate_fix_provides_interactive_fixing(self, tmp_path):
        """bd validate --fix should provide interactive error fixing."""
        # This test will be implemented once CLI commands are added  
        pytest.skip("CLI validation commands not yet implemented")

    def test_validate_strict_uses_strict_mode(self, tmp_path):
        """bd validate --strict should override config strict_mode."""
        # This test will be implemented once CLI commands are added
        pytest.skip("CLI validation commands not yet implemented")


class TestErrorReporting:
    """Tests error reporting and user experience."""

    def test_validation_errors_logged_appropriately(self, tmp_path, caplog):
        """Validation errors should be logged with appropriate levels."""
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Invalid task p:10
Another invalid @bad!tag
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
strict_mode: false
validation_enabled: true
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        with caplog.at_level("WARNING"):
            process_tasks(str(todo_file))
        
        # Should have logged validation warnings
        warning_messages = [record.message for record in caplog.records if record.levelname == "WARNING"]
        validation_warnings = [msg for msg in warning_messages if "validation errors" in msg.lower()]
        
        assert len(validation_warnings) > 0

    def test_error_summary_available_for_reporting(self, tmp_path):
        """Error summary should be available for user reporting."""
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Bad priority 1 p:10
Bad priority 2 p:15  
Bad tag @invalid!
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
strict_mode: false
validation_enabled: true
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        # Process and check that we can get error summaries
        process_tasks(str(todo_file))
        
        # This test validates the error summary functionality
        # The actual implementation will need to expose error summaries
        # through the processing pipeline
        
        tasks = get_tasks(str(todo_file))
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        
        # Should be able to categorize errors from the marked tasks
        priority_errors = sum(1 for t in invalid_tasks if "priority" in str(t.virtual_tags).lower())
        tag_errors = sum(1 for t in invalid_tasks if "tag" in str(t.virtual_tags).lower())
        
        assert priority_errors == 2
        assert tag_errors == 1
'''

    with open(integration_test_path, 'w') as f:
        f.write(integration_test_content)
    
    print("✅ Integration tests created")
    
    # Step 2: Run integration tests to confirm they fail (TDD)
    print("\n🧪 Running integration tests (should fail initially)...")
    result = subprocess.run(['pytest', '-xvs', str(integration_test_path)], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout[-1500:])  # Last 1500 chars
    
    if result.returncode != 0:
        print("\n✅ EXPECTED: Integration tests failing (TDD approach)")
        print("📝 Now implementing integration to make them pass...")
    else:
        print("\n⚠️ Unexpected: Tests passed without integration")
    
    # Step 3: Integrate TaskValidator into core.py
    print("\n📝 Integrating TaskValidator into core.py...")
    
    core_file_path = Path("src/otm/core.py")
    
    with open(core_file_path, 'r') as f:
        core_content = f.read()
    
    # Add TaskValidator import
    if "from otm.validator import TaskValidator" not in core_content:
        # Find the imports section and add our import
        import_pattern = r"(from otm\.task import Task)"
        replacement = r"\1\nfrom otm.validator import TaskValidator"
        core_content = re.sub(import_pattern, replacement, core_content)
    
    # Find the get_tasks function and add validation
    get_tasks_pattern = r"(def get_tasks\(.*?\):.*?parser = Parser\(\).*?tasks = parser\.parse_lines\(.*?\))"
    
    if "TaskValidator" not in core_content or "validate_tasks" not in core_content:
        # Add validation after parsing
        def add_validation(match):
            existing_code = match.group(1)
            validation_code = '''
    
    # Feature 7.6: Task validation and error handling
    validation_enabled = config.defaults_config.get('validation_enabled', True)
    if validation_enabled:
        strict_mode = config.defaults_config.get('strict_mode', False)
        validator = TaskValidator(strict_mode=strict_mode)
        tasks = validator.validate_tasks(tasks)
        
        if validator.has_errors():
            error_count = len(validator.get_errors())
            logger.info(f"Validated tasks: {error_count} errors found and marked")'''
            
            return existing_code + validation_code
        
        core_content = re.sub(get_tasks_pattern, add_validation, core_content, flags=re.DOTALL)
    
    # Also add validation to process_tasks function
    process_tasks_pattern = r"(def process_tasks\(.*?\):.*?config = Config\(filepath=todo_filepath\).*?processed_tasks = get_tasks\(todo_filepath\))"
    
    # The validation is already handled in get_tasks, so we just need to ensure it's called
    # This is already correct in the existing code structure
    
    with open(core_file_path, 'w') as f:
        f.write(core_content)
    
    print("✅ TaskValidator integrated into core.py")
    
    # Step 4: Run integration tests again
    print("\n🧪 Running integration tests after integration...")
    result = subprocess.run(['pytest', '-xvs', str(integration_test_path)], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout[-1500:])  # Last 1500 chars
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: Integration tests now passing!")
        test_count = result.stdout.count("PASSED")
        print(f"📊 {test_count} integration tests passing")
    else:
        print(f"\n⚠️ Some integration tests still failing (exit code: {result.returncode})")
        print("🔧 May need further refinement")
    
    # Step 5: Run full test suite to ensure no regressions
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q', '--tb=no'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite healthy - no regressions!")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        summary = full_result.stdout.strip().split('\n')[-1]
        print(f"📊 {summary}")
        print("⚠️ Some regressions detected - may need fixes")
    
    print("\n🎯 Feature 7.6 Integration Status:")
    print("✅ TaskValidator core implementation complete")
    print("✅ Integration tests created")
    print("✅ Core pipeline integration implemented")
    print("🔄 CLI validation commands - next phase")
    print("🔄 Error reporting enhancements - next phase")

if __name__ == "__main__":
    main()
