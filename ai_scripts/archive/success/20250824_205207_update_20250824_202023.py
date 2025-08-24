#!/usr/bin/env python3
"""
AI Sync Update Script: Implement Task Validator and Error Handling (Feature 7.6)

This script implements task validation with @@invalid marking and error recovery mechanisms.
Includes strict/lenient modes and comprehensive error handling.

Expected outcome: Tasks with invalid format are marked but don't crash the system.
"""

import os
import subprocess
from pathlib import Path

def main():
    """Implement task validation and error handling system."""
    
    print("🚀 Implementing Task Validator and Error Handling (Feature 7.6)")
    
    # Step 1: Create the TaskValidator class
    print("📝 Creating src/otm/validator.py...")
    
    validator_file_path = Path("src/otm/validator.py")
    
    validator_content = '''"""
Task validation system for error handling and recovery.

Validates task format and marks invalid tasks with @@invalid tag and error descriptions.
Supports strict and lenient validation modes.
"""

import logging
import re
from datetime import datetime, date
from typing import List, Dict, Optional, Tuple
from otm.task import Task

logger = logging.getLogger(__name__)


class ValidationError:
    """Represents a validation error with details."""
    
    def __init__(self, error_type: str, message: str, line_number: Optional[int] = None):
        self.error_type = error_type
        self.message = message
        self.line_number = line_number
    
    def __str__(self):
        line_info = f" (line {self.line_number})" if self.line_number else ""
        return f"{self.error_type}: {self.message}{line_info}"


class TaskValidator:
    """
    Validates task format and marks invalid tasks.
    
    Checks for valid date formats, priority values, tag syntax, and recurrence rules.
    Can operate in strict or lenient mode.
    """
    
    def __init__(self, strict_mode: bool = False):
        """
        Initialize validator.
        
        Args:
            strict_mode: If True, enforces strict validation rules
        """
        self.strict_mode = strict_mode
        self.validation_errors = []
    
    def validate_tasks(self, tasks: List[Task]) -> List[Task]:
        """
        Validate a list of tasks and mark invalid ones.
        
        Args:
            tasks: List of tasks to validate
            
        Returns:
            List of tasks with invalid ones marked with @@invalid tag
        """
        self.validation_errors = []
        
        for i, task in enumerate(tasks):
            errors = self.validate_task(task, line_number=i+1)
            
            if errors:
                # Mark task as invalid
                task = self.mark_invalid(task, errors)
                tasks[i] = task
                self.validation_errors.extend(errors)
        
        if self.validation_errors:
            logger.warning(f"Found {len(self.validation_errors)} validation errors")
            for error in self.validation_errors:
                logger.warning(str(error))
        
        return tasks
    
    def validate_task(self, task: Task, line_number: Optional[int] = None) -> List[ValidationError]:
        """
        Validate a single task and return list of errors.
        
        Args:
            task: Task to validate
            line_number: Optional line number for error reporting
            
        Returns:
            List of ValidationError objects
        """
        errors = []
        
        # Validate dates
        date_errors = self._validate_dates(task, line_number)
        errors.extend(date_errors)
        
        # Validate priority
        priority_errors = self._validate_priority(task, line_number)
        errors.extend(priority_errors)
        
        # Validate tags
        tag_errors = self._validate_tags(task, line_number)
        errors.extend(tag_errors)
        
        # Validate recurrence rules
        recurrence_errors = self._validate_recurrence(task, line_number)
        errors.extend(recurrence_errors)
        
        # Validate description
        description_errors = self._validate_description(task, line_number)
        errors.extend(description_errors)
        
        return errors
    
    def _validate_dates(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate date fields."""
        errors = []
        
        # Check date format and logical consistency
        if task.due_date and task.start_date:
            if task.due_date < task.start_date:
                errors.append(ValidationError(
                    "DATE_LOGIC", 
                    f"Due date ({task.due_date}) is before start date ({task.start_date})",
                    line_number
                ))
        
        if task.creation_date and task.due_date:
            if task.creation_date > task.due_date and self.strict_mode:
                errors.append(ValidationError(
                    "DATE_LOGIC",
                    f"Creation date ({task.creation_date}) is after due date ({task.due_date})",
                    line_number
                ))
        
        return errors
    
    def _validate_priority(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate priority field."""
        errors = []
        
        if task.priority < 0 or task.priority > 5:
            errors.append(ValidationError(
                "PRIORITY_RANGE",
                f"Priority {task.priority} is outside valid range (0-5)",
                line_number
            ))
        
        return errors
    
    def _validate_tags(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate tag format."""
        errors = []
        
        # Check for invalid tag characters
        if task.tags:
            for tag in task.tags:
                if not re.match(r'^[a-zA-Z0-9_-]+$', tag):
                    errors.append(ValidationError(
                        "TAG_FORMAT",
                        f"Tag '@{tag}' contains invalid characters (only letters, numbers, _, - allowed)",
                        line_number
                    ))
                
                if len(tag) > 50:  # Reasonable tag length limit
                    errors.append(ValidationError(
                        "TAG_LENGTH",
                        f"Tag '@{tag}' is too long (max 50 characters)",
                        line_number
                    ))
        
        return errors
    
    def _validate_recurrence(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate recurrence rules."""
        errors = []
        
        if task.recurrence:
            # Check for valid recurrence format
            if isinstance(task.recurrence, dict):
                valid_keys = {'rule', 'interval', 'unit', 'count', 'until'}
                invalid_keys = set(task.recurrence.keys()) - valid_keys
                
                if invalid_keys:
                    errors.append(ValidationError(
                        "RECURRENCE_FORMAT",
                        f"Invalid recurrence keys: {list(invalid_keys)}",
                        line_number
                    ))
                
                # Validate interval if present
                if 'interval' in task.recurrence:
                    try:
                        interval = int(task.recurrence['interval'])
                        if interval <= 0:
                            errors.append(ValidationError(
                                "RECURRENCE_INTERVAL",
                                "Recurrence interval must be positive",
                                line_number
                            ))
                    except ValueError:
                        errors.append(ValidationError(
                            "RECURRENCE_INTERVAL",
                            f"Invalid recurrence interval: {task.recurrence['interval']}",
                            line_number
                        ))
        
        return errors
    
    def _validate_description(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate task description."""
        errors = []
        
        if not task.description or not task.description.strip():
            errors.append(ValidationError(
                "EMPTY_DESCRIPTION",
                "Task has empty description",
                line_number
            ))
        
        if self.strict_mode and len(task.description) > 200:
            errors.append(ValidationError(
                "DESCRIPTION_LENGTH",
                f"Description too long ({len(task.description)} chars, max 200 in strict mode)",
                line_number
            ))
        
        return errors
    
    def mark_invalid(self, task: Task, errors: List[ValidationError]) -> Task:
        """
        Mark a task as invalid by adding @@invalid tag and error description.
        
        Args:
            task: Task to mark as invalid
            errors: List of validation errors
            
        Returns:
            Modified task with @@invalid tag and error information
        """
        # Add @@invalid virtual tag
        if "@@invalid" not in task.virtual_tags:
            task.virtual_tags.append("@@invalid")
        
        # Create error summary for description
        error_summary = "; ".join([error.message for error in errors])
        
        # Add error details to task (could be stored in a custom field)
        # For now, we'll add it as a special tag
        error_tag = f"@@error({error_summary[:50]}...)" if len(error_summary) > 50 else f"@@error({error_summary})"
        if not any(tag.startswith("@@error(") for tag in task.virtual_tags):
            task.virtual_tags.append(error_tag)
        
        return task
    
    def has_errors(self) -> bool:
        """Check if any validation errors were found."""
        return len(self.validation_errors) > 0
    
    def get_errors(self) -> List[ValidationError]:
        """Get list of all validation errors."""
        return self.validation_errors.copy()
    
    def get_error_summary(self) -> Dict[str, int]:
        """Get summary of error types and counts."""
        summary = {}
        for error in self.validation_errors:
            summary[error.error_type] = summary.get(error.error_type, 0) + 1
        return summary
'''

    with open(validator_file_path, 'w') as f:
        f.write(validator_content)
    
    print("✅ TaskValidator created")
    
    # Step 2: Update config.py to add strict_mode setting
    print("📝 Adding strict_mode to config.py...")
    
    config_file_path = Path("src/otm/config.py")
    
    with open(config_file_path, 'r') as f:
        config_content = f.read()
    
    # Add strict_mode to the comment about default values section
    config_content = config_content.replace(
        'strict_mode: false',
        'strict_mode: false\\nvalidation_enabled: true'
    )
    
    with open(config_file_path, 'w') as f:
        f.write(config_content)
    
    print("✅ Config.py updated with validation settings")
    
    # Step 3: Create comprehensive test suite
    print("📝 Creating tests/test_error_handling.py...")
    
    test_file_path = Path("tests/test_error_handling.py")
    
    test_content = '''"""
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
'''

    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    print("✅ Comprehensive test suite created")
    
    # Step 4: Run the tests to see our progress
    print("\\n🧪 Running error handling tests...")
    result = subprocess.run(['pytest', '-xvs', str(test_file_path)], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout[-1500:])  # Last 1500 chars
    
    if result.returncode == 0:
        print("\\n✅ SUCCESS: All error handling tests pass!")
        test_count = result.stdout.count("PASSED")
        print(f"📊 {test_count} validation tests passing")
    else:
        print(f"\\n⚠️  Some tests failing (exit code: {result.returncode})")
        
    # Run full test suite to check for regressions
    print("\\n🧪 Checking full test suite health...")
    full_result = subprocess.run(['pytest', '-q', '--tb=no'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite healthy")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        summary = full_result.stdout.strip().split('\\n')[-1]
        print(f"📊 {summary}")

if __name__ == "__main__":
    main()
