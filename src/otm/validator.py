"""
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
