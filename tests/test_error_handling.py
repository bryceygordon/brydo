"""
Tests for Feature 7.6: Error Handling & Recovery
- Task Validation
- Strict/Lenient Modes
- Error Recovery
- Invalid Task Marking
"""
import pytest
from datetime import date, timedelta
from otm.validator import TaskValidator, ValidationError
from otm.task import Task


class TestTaskValidator:
    """Tests the task validation system."""

    def test_validator_creates_without_errors(self):
        """TaskValidator should initialize properly in both modes."""
        lenient_validator = TaskValidator(strict_mode=False)
        strict_validator = TaskValidator(strict_mode=True)
        
        assert lenient_validator.strict_mode is False
        assert strict_validator.strict_mode is True

    def test_valid_task_passes_validation(self):
        """A properly formatted task should pass validation."""
        task = Task(
            raw_line="Valid task @work p:2 d:2025-12-31",
            description="Valid task",
            tags=['work'],
            priority=2,
            due_date=date(2025, 12, 31)
        )
        
        validator = TaskValidator()
        errors = validator.validate_task(task)
        
        assert len(errors) == 0

    def test_invalid_priority_detected(self):
        """Tasks with invalid priority should be detected."""
        task = Task(
            raw_line="Task with bad priority",
            description="Task with bad priority",
            priority=10  # Invalid: outside 0-5 range
        )
        
        validator = TaskValidator()
        errors = validator.validate_task(task)
        
        assert len(errors) == 1
        assert errors[0].error_type == "PRIORITY_RANGE"
        assert "10" in errors[0].message

    def test_date_logic_validation(self):
        """Tasks with illogical dates should be detected."""
        task = Task(
            raw_line="Task with bad dates",
            description="Task with bad dates",
            start_date=date(2025, 12, 31),
            due_date=date(2025, 1, 1)  # Due before start
        )
        
        validator = TaskValidator()
        errors = validator.validate_task(task)
        
        assert len(errors) == 1
        assert errors[0].error_type == "DATE_LOGIC"
        assert "before start date" in errors[0].message

    def test_invalid_tag_characters(self):
        """Tags with invalid characters should be detected."""
        task = Task(
            raw_line="Task with bad tag @invalid!tag",
            description="Task with bad tag",
            tags=['invalid!tag']  # Invalid: contains !
        )
        
        validator = TaskValidator()
        errors = validator.validate_task(task)
        
        assert len(errors) == 1
        assert errors[0].error_type == "TAG_FORMAT"
        assert "invalid!tag" in errors[0].message

    def test_empty_description_detected(self):
        """Tasks with empty descriptions should be detected."""
        task = Task(
            raw_line="   ",
            description="",
            priority=1
        )
        
        validator = TaskValidator()
        errors = validator.validate_task(task)
        
        assert len(errors) == 1
        assert errors[0].error_type == "EMPTY_DESCRIPTION"

    def test_mark_invalid_adds_tags(self):
        """Invalid tasks should be marked with @@invalid tag."""
        task = Task(
            raw_line="Invalid task",
            description="Invalid task",
            priority=10  # Invalid
        )
        
        validator = TaskValidator()
        errors = validator.validate_task(task)
        marked_task = validator.mark_invalid(task, errors)
        
        assert "@@invalid" in marked_task.virtual_tags
        assert any(tag.startswith("@@error(") for tag in marked_task.virtual_tags)

    def test_strict_mode_more_restrictive(self):
        """Strict mode should catch more errors than lenient mode."""
        long_description = "x" * 250  # Very long description
        task = Task(
            raw_line=long_description,
            description=long_description
        )
        
        lenient_validator = TaskValidator(strict_mode=False)
        strict_validator = TaskValidator(strict_mode=True)
        
        lenient_errors = lenient_validator.validate_task(task)
        strict_errors = strict_validator.validate_task(task)
        
        assert len(strict_errors) > len(lenient_errors)

    def test_validate_tasks_processes_list(self):
        """validate_tasks should process a list and mark invalid ones."""
        tasks = [
            Task(raw_line="Good task", description="Good task"),
            Task(raw_line="Bad priority", description="Bad priority", priority=10),
            Task(raw_line="Another good task", description="Another good task")
        ]
        
        validator = TaskValidator()
        result_tasks = validator.validate_tasks(tasks)
        
        # Should have same number of tasks
        assert len(result_tasks) == 3
        
        # Second task should be marked invalid
        assert "@@invalid" not in result_tasks[0].virtual_tags
        assert "@@invalid" in result_tasks[1].virtual_tags
        assert "@@invalid" not in result_tasks[2].virtual_tags
        
        # Should have error summary
        assert validator.has_errors()
        assert len(validator.get_errors()) == 1

    def test_error_summary_counts(self):
        """Validator should provide error summary with counts."""
        tasks = [
            Task(raw_line="", description="", priority=10),  # Empty desc + bad priority
            Task(raw_line="Bad tag", description="Bad tag", tags=['bad@tag']),  # Bad tag
            Task(raw_line="Another bad priority", description="Test", priority=-1)  # Bad priority
        ]
        
        validator = TaskValidator()
        validator.validate_tasks(tasks)
        
        summary = validator.get_error_summary()
        
        assert summary["PRIORITY_RANGE"] == 2  # Two priority errors
        assert summary["EMPTY_DESCRIPTION"] == 1  # One empty description
        assert summary["TAG_FORMAT"] == 1  # One bad tag


class TestErrorRecovery:
    """Tests error recovery mechanisms."""

    def test_invalid_tasks_dont_crash_processing(self):
        """Invalid tasks should be marked but not crash the system."""
        # This would be tested with integration to core.py
        # For now, just test that validation doesn't raise exceptions
        
        invalid_tasks = [
            Task(raw_line="", description=""),  # Empty
            Task(raw_line="Bad", description="Bad", priority=999),  # Bad priority
            Task(raw_line="Dates", description="Dates", 
                 start_date=date(2025, 12, 31), due_date=date(2025, 1, 1))  # Bad dates
        ]
        
        validator = TaskValidator()
        
        # Should not raise exception
        try:
            validated_tasks = validator.validate_tasks(invalid_tasks)
            assert len(validated_tasks) == 3  # All tasks preserved
            assert all("@@invalid" in task.virtual_tags for task in validated_tasks)
        except Exception as e:
            pytest.fail(f"Validation raised unexpected exception: {e}")


class TestValidationConfiguration:
    """Tests validation configuration options."""

    def test_validation_can_be_disabled(self):
        """Validation should be configurable."""
        # This would test integration with config
        # For now, just test validator behavior
        
        task_with_error = Task(
            raw_line="Bad task",
            description="Bad task", 
            priority=10
        )
        
        # Lenient mode should still catch critical errors
        validator = TaskValidator(strict_mode=False)
        errors = validator.validate_task(task_with_error)
        
        assert len(errors) == 1  # Should still catch priority error

    def test_error_reporting_is_clear(self):
        """Error messages should be clear and actionable."""
        task = Task(
            raw_line="Task @bad!tag p:10",
            description="Task",
            tags=['bad!tag'],
            priority=10
        )
        
        validator = TaskValidator()
        errors = validator.validate_task(task, line_number=42)
        
        assert len(errors) == 2
        
        # Check error messages are informative
        priority_error = [e for e in errors if e.error_type == "PRIORITY_RANGE"][0]
        tag_error = [e for e in errors if e.error_type == "TAG_FORMAT"][0]
        
        assert "10" in priority_error.message
        assert "0-5" in priority_error.message
        assert "bad!tag" in tag_error.message
        assert priority_error.line_number == 42
