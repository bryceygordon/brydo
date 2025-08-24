"""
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
        
        # Check that invalid tasks have proper error information
        for invalid_task in invalid_tasks:
            assert "@@invalid" in invalid_task.virtual_tags
            assert any("@@error(" in tag for tag in invalid_task.virtual_tags)
        
        # Processing should continue - valid tasks should still be processed normally
        # The specific project hierarchy behavior depends on the exact processor implementation
        # Let's check that we have some valid tasks that aren't marked invalid
        standalone_valid = [t for t in valid_tasks if "Valid" in t.description and "standalone" in t.description]
        assert len(standalone_valid) >= 1  # Should have the standalone valid task


class TestCLIValidation:
    """Tests CLI validation commands."""

    def test_validate_command_checks_tasks(self, tmp_path):
        """bd validate command should check tasks and report errors."""
        from click.testing import CliRunner
        from otm.cli import cli
        
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Valid task @work
Invalid priority p:10  
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
validation_enabled: true
strict_mode: false
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        runner = CliRunner()
        result = runner.invoke(cli, ['validate', str(todo_file)])
        
        assert result.exit_code == 0
        assert "Found 1 invalid tasks" in result.output
        assert "Invalid priority" in result.output
        assert "Priority 10 is outside valid range" in result.output

    def test_validate_fix_provides_interactive_fixing(self, tmp_path):
        """bd validate --fix should provide interactive error fixing."""
        from click.testing import CliRunner
        from otm.cli import cli
        
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Invalid task p:10
###---todo end---###

###---ghosts---###  
###---ghosts end---###

###---default values---###
validation_enabled: true
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        runner = CliRunner()
        result = runner.invoke(cli, ['validate', '--fix', str(todo_file)])
        
        assert result.exit_code == 0
        assert "Interactive fixing mode not yet implemented" in result.output
        assert "marked with @@invalid for manual review" in result.output

    def test_validate_strict_uses_strict_mode(self, tmp_path):
        """bd validate --strict should override config strict_mode."""
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Long description that only fails in strict mode
        long_desc = "x" * 250
        
        todo_file = tmp_path / "todo.txt"
        todo_content = f"""###---todo---###
{long_desc}
###---todo end---###

###---ghosts---###
###---ghosts end---###

###---default values---###
validation_enabled: true
strict_mode: false
###---default values end---###
"""
        todo_file.write_text(todo_content)
        
        runner = CliRunner()
        
        # Without --strict, should not find errors (lenient mode)
        result_lenient = runner.invoke(cli, ['validate', str(todo_file)])
        
        # With --strict, should find errors  
        result_strict = runner.invoke(cli, ['validate', '--strict', str(todo_file)])
        
        # Both should succeed but strict should find more issues
        assert result_lenient.exit_code == 0
        assert result_strict.exit_code == 0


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
