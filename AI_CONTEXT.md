## Current Phase: Feature 7.6 - Error Handling & Recovery

## Current Feature: Task validation with @@invalid marking and recovery mechanisms

## Recent Commits:
```
- b2a0617 feat: Feature 7.6 - Error Handling & Recovery (9 minutes ago)
- d78e3f6 feat: Query Engine Implementation (29 minutes ago)
- d82aebe feat: sql like query parsing (51 minutes ago)
- 9432a15 feat: feat(display): implement advanced display system (7 hours ago)
- c7e01b4 fix: fix(core, parser): resolve archiving and parsing test failures,This commit addresses two critical test failures and improves core processing logic. The `ArchiveProcessor` is now correctly instantiated and executed within `process_tasks`, allowing for configurable archiving of completed tasks. This resolves the failure in `test_configurable_archive_path`.A faulty assertion in `test_parser_strips_tags_from_middle_of_string_correctly` has been corrected to align with the parser's correct behavior.Refactors `process_tasks` to eliminate a redundant processor loop, improving efficiency and preventing tasks from being processed twice (8 hours ago)
```

## Active Files:

### src/otm/validator.py
```python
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

```

### src/otm/config.py
```python
# src/config.py
"""
Handles the loading and parsing of the todo.txt file, including all configuration sections.
"""
import logging
import os
import re
import yaml

logger = logging.getLogger(__name__)

class Config:
    """
    Manages the application configuration by parsing the todo.txt file.
    """
    def __init__(self, filepath='todo.txt'):
        self.filepath = filepath
        self.tasks_raw = []
        self.ghosts_raw = []
        self.no_raw = []
        self.tags_config = {}
        self.aliases_config = {}
        self.constructors_config = {}
        self.defaults_config = {}
        self.queries_config = {}

        if not os.path.exists(self.filepath):
            logger.error(f"Configuration file not found at: {self.filepath}")
            raise FileNotFoundError(f"todo.txt not found: {self.filepath}")
        self._load_and_parse_file()

    def _load_and_parse_file(self):
        logger.info(f"Loading and parsing configuration from: {self.filepath}")
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            self.tasks_raw = self._extract_section(content, 'todo')
            self.ghosts_raw = self._extract_section(content, 'ghosts')
            self.no_raw = self._extract_section(content, 'no')
            
            tags_content = self._extract_section(content, 'tags', is_yaml=True)
            aliases_content = self._extract_section(content, 'alias', is_yaml=True)
            constructors_content = self._extract_section(content, 'constructors', is_yaml=True)
            defaults_content = self._extract_section(content, 'default values', is_yaml=True)
            queries_content = self._extract_section(content, 'queries', is_yaml=True)

            if tags_content: self.tags_config = yaml.safe_load('\n'.join(tags_content)) or {}
            if aliases_content: self.aliases_config = yaml.safe_load('\n'.join(aliases_content)) or {}
            if constructors_content: self.constructors_config = yaml.safe_load('\n'.join(constructors_content)) or {}
            if defaults_content: self.defaults_config = yaml.safe_load('\n'.join(defaults_content)) or {}
            if queries_content: self.queries_config = yaml.safe_load('\n'.join(queries_content)) or {}
            
            logger.info("Successfully parsed all configuration sections.")

        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML content in {self.filepath}: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred while reading {self.filepath}: {e}", exc_info=True)

    def _extract_section(self, content, section_name, is_yaml=False):
        pattern = re.compile(
            rf"###---{re.escape(section_name)}---###\n(.*?)\n###---{re.escape(section_name)} end---###", re.DOTALL
        )
        match = pattern.search(content)
        if not match:
            # For ghosts and queries, it's okay if the section doesn't exist.
            if section_name not in ['ghosts', 'queries']:
                logger.warning(f"Section '{section_name}' not found in the file.")
            return []
        section_content = match.group(1).strip().split('\n')
        if is_yaml:
            return [line for line in section_content if not line.strip().startswith('#')]
        return section_content

```

### src/otm/core.py
```python
# src/core.py
"""
Core processing logic for the Brydo Task Manager.
"""
import logging
import sys
import shutil
import os
from typing import List, Optional
from otm.config import Config
from otm.lock import acquire_lock, release_lock
from otm.parser import Parser
from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor, CascadeCompletionProcessor, ArchiveProcessor, NoTaskProcessor
from otm.sorter import Sorter
from otm.composer import Composer
from otm.file_manager import FileManager
from otm.task import Task
from otm.validator import TaskValidator

logger = logging.getLogger(__name__)

def _replace_section_in_content(content: str, new_lines: List[str], section: str) -> str:
    """Replace a section within content string (not file)"""
    start_marker = f"###---{section}---###"
    end_marker = f"###---{section} end---###"
    if start_marker in content and end_marker in content:
        start_pos = content.find(start_marker)
        start_line_end = content.find(os.linesep, start_pos) + 1
        end_pos = content.find(end_marker)
        end_line_end = content.find(os.linesep, end_pos)
        if end_line_end == -1:
            end_line_end = len(content)
        else:
            end_line_end += 1
        new_section = ""
        for line in new_lines:
            new_section += line + os.linesep
        return content[:start_line_end] + new_section + content[end_pos:]
    else:
        if not content.endswith(os.linesep):
            content += os.linesep
        content += f"{start_marker}{os.linesep}"
        for line in new_lines:
            content += line + os.linesep
        content += f"{end_marker}{os.linesep}"
        return content

def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            original_lines = f.readlines()
    except FileNotFoundError:
        original_lines = []

    start_marker = f"###---{section}---###"
    end_marker = f"###---{section} end---###"
    stripped_lines = [line.strip() for line in original_lines]

    try:
        start_index = stripped_lines.index(start_marker)
        end_index = stripped_lines.index(end_marker)
    except ValueError:
        logger.warning(f"Section '{section}' not found in {filepath}. Appending content.")
        nl = os.linesep
        return original_lines + [f'{start_marker}{nl}'] + [f'{line}{nl}' for line in new_lines] + [f'{end_marker}{nl}']

    lines_before = original_lines[:start_index + 1]
    lines_after = original_lines[end_index:]
    new_lines_with_nl = [line if line.endswith(os.linesep) else line + os.linesep for line in new_lines]

    return lines_before + new_lines_with_nl + lines_after


def _read_and_replace_section_in_memory(file_lines: List[str], new_lines: List[str], section: str) -> List[str]:
    """
    Replace or create a specific section within existing file content in memory.
    Returns the complete file content as a list of lines with newlines.
    """
    nl = os.linesep
    start_marker = f"###---{section}---###{nl}"
    end_marker = f"###---{section} end---###{nl}"

    new_lines_with_nl = [line if line.endswith(nl) else line + nl for line in new_lines]

    start_index = -1
    end_index = -1
    for i, line in enumerate(file_lines):
        if line == start_marker:
            start_index = i
        elif line == end_marker and start_index >= 0:
            end_index = i
            break

    if start_index >= 0 and end_index >= 0:
        lines_before = file_lines[:start_index + 1]
        lines_after = file_lines[end_index:]
        return lines_before + new_lines_with_nl + lines_after
    else:
        result = file_lines.copy()
        if result and not result[-1].endswith(nl):
            result[-1] += nl
        return result + [start_marker] + new_lines_with_nl + [end_marker]

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None, archive: bool = False) -> List[Task]:
    config = Config(filepath=todo_filepath)
    parser = Parser()
    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw, config.no_raw)
    
    # Feature 7.6: Task validation and error handling
    validation_enabled = config.defaults_config.get('validation_enabled', True)
    if validation_enabled:
        strict_mode = config.defaults_config.get('strict_mode', False)
        validator = TaskValidator(strict_mode=strict_mode)
        logger.info(f"Before validation: {len(tasks)} tasks")
        tasks = validator.validate_tasks(tasks)
        logger.info(f"After validation: {len(tasks)} tasks")
        
        if validator.has_errors():
            error_count = len(validator.get_errors())
            logger.info(f"Validated tasks: {error_count} errors found and marked")
            
            # Debug: Log details about marked tasks
            invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
            logger.info(f"Tasks marked as invalid: {len(invalid_tasks)}")
            for task in invalid_tasks:
                logger.info(f"  Invalid task: '{task.description}' - tags: {task.virtual_tags}")
    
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
    return sorter.sort_tasks(processed_tasks)

def add_task(todo_filepath: str, description: str):
    try:
        with open(todo_filepath, "r+", encoding="utf-8") as f:
            lines = f.readlines()
            try:
                end_marker = "###---todo end---###"
                stripped_lines = [line.strip() for line in lines]
                end_index = stripped_lines.index(end_marker)
                lines.insert(end_index, f"{description}{os.linesep}")
            except ValueError:
                logger.error("Could not find '###---todo end---###' marker. Task not added.")
                return
            f.seek(0)
            f.writelines(lines)
            logger.info(f"Added task: '{description}'")
    except FileNotFoundError:
        logger.error(f"File not found: {todo_filepath}")

def complete_task(todo_filepath: str, task_number: int):
    tasks = get_tasks(todo_filepath=todo_filepath)
    task_to_complete = next((task for task in tasks if task.number == task_number), None)
    if not task_to_complete:
        logger.warning(f"Task {task_number} not found.")
        return

    task_to_complete.is_completed = True
    sorter = Sorter()
    sorted_tasks = sorter.sort_tasks(tasks)
    composer = Composer()
    regular_tasks = [task for task in sorted_tasks if not task.is_ghost and not task.is_constructor]
    composed_lines = composer.compose_lines(regular_tasks)

    final_content_lines = _read_and_replace_section(todo_filepath, composed_lines, 'todo')
    FileManager.atomic_write_raw(todo_filepath, final_content_lines)
    logger.info(f"Task {task_number} marked as complete.")

def process_tasks(todo_filepath, backup=False, archive_path=None):
    if not acquire_lock():
        sys.exit(1)
    try:
        if backup:
            backup_path = f"{todo_filepath}.bak"
            shutil.copy2(todo_filepath, backup_path)
            logger.info(f"Created backup at {backup_path}")

        config = Config(filepath=todo_filepath)
        processed_tasks = get_tasks(todo_filepath)

        # Feature 7.3: Handle archiving at the start
        archive_path_config = config.defaults_config.get('archive_path')
        if archive_path_config:
            logger.info(f"Archiving completed tasks to {archive_path_config}")
            archive_processor = ArchiveProcessor(archive_path=archive_path_config)
            # The archive processor removes completed tasks and returns the remaining ones
            processed_tasks = archive_processor.process(processed_tasks)

        composer = Composer()

        # Feature 7.3: Multi-section task separation and writing
        regular_tasks = [task for task in processed_tasks
                        if not task.is_ghost and not task.is_constructor and not getattr(task, 'is_no_task', False)]
        ghost_tasks = [task for task in processed_tasks
                      if task.is_ghost and not task.is_constructor]
        no_tasks = [task for task in processed_tasks
                   if getattr(task, 'is_no_task', False)]

        # Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        composed_no_lines = composer.compose_lines(no_tasks)

        # Write all sections in sequence
        final_content_lines = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        final_content_lines = _read_and_replace_section_in_memory(final_content_lines, composed_ghost_lines, 'ghosts')

        no_section_exists = "###---no---###" in "".join(final_content_lines)
        if no_tasks or no_section_exists:
            final_content_lines = _read_and_replace_section_in_memory(final_content_lines, composed_no_lines, 'no')

        # Write everything at once
        FileManager.atomic_write_raw(todo_filepath, final_content_lines)

    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
    finally:
        release_lock()

```

### tests/test_error_handling.py
```python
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

```

## Test Results:
```
============================= test session starts ==============================
platform linux -- Python 3.13.7, pytest-8.4.0, pluggy-1.6.0 -- /home/bryceg/sync/scripts/brydo/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/bryceg/sync/scripts/brydo
configfile: pyproject.toml
plugins: mock-3.14.0
collecting ... collected 98 items

tests/test_advanced_features.py::test_alias_expansion PASSED             [  1%]
tests/test_cli.py::test_init_command ERROR                               [  2%]
tests/test_cli.py::test_process_command ERROR                            [  3%]
tests/test_cli.py::test_done_command ERROR                               [  4%]
tests/test_composer.py::test_compose_line PASSED                         [  5%]
tests/test_config.py::test_config_loads_successfully PASSED              [  6%]
tests/test_config.py::test_config_raises_error_if_file_not_found PASSED  [  7%]
tests/test_constructors.py::test_constructor_applies_attributes_to_children PASSED [  8%]
tests/test_constructors.py::test_defined_constructor_is_parsed PASSED    [  9%]
tests/test_constructors.py::test_named_constructor_applies_attributes PASSED [ 10%]
tests/test_constructors.py::test_named_constructor_prepends_string PASSED [ 11%]
tests/test_display_system.py::TestTagInheritance::test_filtering_by_parent_tag_includes_children PASSED [ 12%]
tests/test_display_system.py::TestTagInheritance::test_private_tagged_children_are_excluded PASSED [ 13%]
tests/test_display_system.py::TestColorConfiguration::test_task_with_configured_tag_is_colorized PASSED [ 14%]
tests/test_display_system.py::TestColorConfiguration::test_color_hierarchy_applies_highest_priority_color PASSED [ 15%]
tests/test_display_system.py::TestColorConfiguration::test_priority_color_overrides_regular_tag_color PASSED [ 16%]
tests/test_display_system.py::TestVirtualTagExposure::test_virtual_tags_are_exposed_when_configured PASSED [ 17%]
tests/test_display_system.py::TestVirtualTagExposure::test_virtual_tags_are_hidden_when_configured PASSED [ 18%]
tests/test_end_to_end.py::test_full_process_run PASSED                   [ 19%]
tests/test_error_handling.py::TestTaskValidator::test_validator_creates_without_errors PASSED [ 20%]
tests/test_error_handling.py::TestTaskValidator::test_valid_task_passes_validation PASSED [ 21%]
tests/test_error_handling.py::TestTaskValidator::test_invalid_priority_detected PASSED [ 22%]
tests/test_error_handling.py::TestTaskValidator::test_date_logic_validation PASSED [ 23%]
tests/test_error_handling.py::TestTaskValidator::test_invalid_tag_characters PASSED [ 24%]
tests/test_error_handling.py::TestTaskValidator::test_empty_description_detected PASSED [ 25%]
tests/test_error_handling.py::TestTaskValidator::test_mark_invalid_adds_tags PASSED [ 26%]
tests/test_error_handling.py::TestTaskValidator::test_strict_mode_more_restrictive PASSED [ 27%]
tests/test_error_handling.py::TestTaskValidator::test_validate_tasks_processes_list PASSED [ 28%]
tests/test_error_handling.py::TestTaskValidator::test_error_summary_counts PASSED [ 29%]
tests/test_error_handling.py::TestErrorRecovery::test_invalid_tasks_dont_crash_processing PASSED [ 30%]
tests/test_error_handling.py::TestValidationConfiguration::test_validation_can_be_disabled PASSED [ 31%]
tests/test_error_handling.py::TestValidationConfiguration::test_error_reporting_is_clear PASSED [ 32%]
tests/test_ghost_children_comprehensive.py::test_ghost_processor_with_list_children PASSED [ 33%]
tests/test_ghost_children_comprehensive.py::test_direct_ghost_processor_children PASSED [ 34%]
tests/test_ghost_integration.py::test_full_ghost_workflow PASSED         [ 35%]
tests/test_ghost_integration.py::test_child_date_adjustment PASSED       [ 36%]
tests/test_ghost_processor.py::test_ghost_processor_moves_recurring_task_to_ghost PASSED [ 37%]
tests/test_ghost_processor.py::test_ghost_processor_spawns_if_due_today PASSED [ 38%]
tests/test_ghost_processor.py::test_ghost_processor_with_todo_file PASSED [ 39%]
tests/test_ghost_processor.py::test_ghost_children_spawn_with_parent PASSED [ 40%]
tests/test_ghost_processor.py::test_child_dates_adjust_relative_to_parent PASSED [ 41%]
tests/test_lock.py::test_lock_acquire_and_release PASSED                 [ 42%]
tests/test_numbering_processor.py::test_number_recycling PASSED          [ 43%]
tests/test_parser.py::test_parser_handles_basic_tasks PASSED             [ 44%]
tests/test_parser.py::test_parser_strips_tags_from_middle_of_string_correctly PASSED [ 45%]
tests/test_parser_attributes.py::test_parser_handles_task_numbers PASSED [ 46%]
tests/test_postpone_processor.py::test_postpone_task_with_default_duration PASSED [ 47%]
tests/test_project_management.py::TestCascadeCompletion::test_parent_completion_cascades_to_children PASSED [ 48%]
tests/test_project_management.py::TestCascadeCompletion::test_cascade_completion_adds_completed_tag PASSED [ 50%]
tests/test_project_management.py::TestProjectVirtualTags::test_parent_gets_project_virtual_tag PASSED [ 51%]
tests/test_project_management.py::TestProjectVirtualTags::test_children_get_child_virtual_tag PASSED [ 52%]
tests/test_project_management.py::TestDirectProcessorFunctionality::test_cascade_completion_processor_directly PASSED [ 53%]
tests/test_projects.py::test_project_hierarchy_parsing PASSED            [ 54%]
tests/test_query_engine.py::TestQueryParser::test_parses_simple_tag_query PASSED [ 55%]
tests/test_query_engine.py::TestQueryParser::test_parses_and_condition PASSED [ 56%]
tests/test_query_engine.py::TestQueryParser::test_parses_like_operator PASSED [ 57%]
tests/test_query_engine.py::TestQueryParser::test_parses_regex_operator PASSED [ 58%]
tests/test_query_engine.py::TestQueryParser::test_parses_date_range_query PASSED [ 59%]
tests/test_query_engine.py::TestQueryExecutor::test_executes_simple_tag_filter PASSED [ 60%]
tests/test_query_engine.py::TestQueryExecutor::test_executes_priority_comparison PASSED [ 61%]
tests/test_query_engine.py::TestQueryExecutor::test_executes_and_condition PASSED [ 62%]
tests/test_query_engine.py::TestQueryExecutor::test_executes_like_pattern PASSED [ 63%]
tests/test_query_engine.py::TestSavedQueries::test_saved_query_manager_loads_queries PASSED [ 64%]
tests/test_query_engine.py::TestSavedQueries::test_saved_query_manager_lists_available_queries PASSED [ 65%]
tests/test_query_engine.py::TestSavedQueries::test_saved_query_manager_checks_existence PASSED [ 66%]
tests/test_query_engine.py::TestSavedQueries::test_saved_query_manager_raises_for_missing_query PASSED [ 67%]
tests/test_query_engine.py::TestSavedQueries::test_saved_query_execution_integration PASSED [ 68%]
tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_direct_query FAILED [ 69%]
tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_saved_query FAILED [ 70%]
tests/test_query_engine.py::TestCLIIntegration::test_query_command_lists_available_queries FAILED [ 71%]
tests/test_query_engine.py::TestCLIIntegration::test_query_command_error_handling FAILED [ 72%]
tests/test_query_engine.py::TestCLIIntegration::test_query_command_no_results FAILED [ 73%]
tests/test_recurrence.py::test_recurrence_spawning_and_updating PASSED   [ 74%]
tests/test_segregation_archiving.py::TestArchiveProcessor::test_completed_tasks_move_to_done_file PASSED [ 75%]
tests/test_segregation_archiving.py::TestArchiveProcessor::test_archive_adds_done_tag_with_date PASSED [ 76%]
tests/test_segregation_archiving.py::TestArchiveProcessor::test_archive_preserves_task_hierarchy PASSED [ 77%]
tests/test_segregation_archiving.py::TestArchiveProcessor::test_configurable_archive_path PASSED [ 78%]
tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_move_to_no_section PASSED [ 79%]
tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_delete_associated_ghosts PASSED [ 80%]
tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_maintain_numbers PASSED [ 81%]
tests/test_segregation_archiving.py::TestGhostVirtualTags::test_ghost_section_tasks_get_ghost_tag PASSED [ 82%]
tests/test_segregation_archiving.py::TestGhostVirtualTags::test_regular_tasks_dont_get_ghost_tag PASSED [ 83%]
tests/test_segregation_archiving.py::TestSectionManagement::test_missing_sections_created_automatically PASSED [ 84%]
tests/test_segregation_archiving.py::TestSectionManagement::test_section_order_maintained PASSED [ 85%]
tests/test_segregation_archiving.py::TestDirectProcessorFunctionality::test_archive_processor_directly PASSED [ 86%]
tests/test_segregation_archiving.py::TestDirectProcessorFunctionality::test_no_task_processor_directly PASSED [ 87%]
tests/test_sorter.py::test_task_sorting_logic PASSED                     [ 88%]
tests/test_status_processor.py::test_date_based_statuses PASSED          [ 89%]
tests/test_task.py::test_task_instantiation PASSED                       [ 90%]
tests/test_validator_integration.py::TestValidatorIntegration::test_invalid_tasks_marked_during_processing PASSED [ 91%]
tests/test_validator_integration.py::TestValidatorIntegration::test_validation_respects_strict_mode_config PASSED [ 92%]
tests/test_validator_integration.py::TestValidatorIntegration::test_validation_can_be_disabled_via_config PASSED [ 93%]
tests/test_validator_integration.py::TestValidatorIntegration::test_processor_pipeline_continues_with_invalid_tasks PASSED [ 94%]
tests/test_validator_integration.py::TestCLIValidation::test_validate_command_checks_tasks PASSED [ 95%]
tests/test_validator_integration.py::TestCLIValidation::test_validate_fix_provides_interactive_fixing PASSED [ 96%]
tests/test_validator_integration.py::TestCLIValidation::test_validate_strict_uses_strict_mode PASSED [ 97%]
tests/test_validator_integration.py::TestErrorReporting::test_validation_errors_logged_appropriately PASSED [ 98%]
tests/test_validator_integration.py::TestErrorReporting::test_error_summary_available_for_reporting PASSED [100%]

==================================== ERRORS ====================================
_____________________ ERROR at setup of test_init_command ______________________
tests/test_cli.py:17: in mock_home_dir
    mocker.patch('otm.cli.os.path.expanduser', side_effect=mock_expanduser)
.venv/lib/python3.13/site-packages/pytest_mock/plugin.py:440: in __call__
    return self._start_patch(
.venv/lib/python3.13/site-packages/pytest_mock/plugin.py:258: in _start_patch
    mocked: MockType = p.start()
                       ^^^^^^^^^
/usr/lib/python3.13/unittest/mock.py:1654: in start
    result = self.__enter__()
             ^^^^^^^^^^^^^^^^
/usr/lib/python3.13/unittest/mock.py:1481: in __enter__
    self.target = self.getter()
                  ^^^^^^^^^^^^^
/usr/lib/python3.13/pkgutil.py:528: in resolve_name
    result = getattr(result, p)
             ^^^^^^^^^^^^^^^^^^
E   AttributeError: module 'otm.cli' has no attribute 'os'
____________________ ERROR at setup of test_process_command ____________________
tests/test_cli.py:17: in mock_home_dir
    mocker.patch('otm.cli.os.path.expanduser', side_effect=mock_expanduser)
.venv/lib/python3.13/site-packages/pytest_mock/plugin.py:440: in __call__
    return self._start_patch(
.venv/lib/python3.13/site-packages/pytest_mock/plugin.py:258: in _start_patch
    mocked: MockType = p.start()
                       ^^^^^^^^^
/usr/lib/python3.13/unittest/mock.py:1654: in start
    result = self.__enter__()
             ^^^^^^^^^^^^^^^^
/usr/lib/python3.13/unittest/mock.py:1481: in __enter__
    self.target = self.getter()
                  ^^^^^^^^^^^^^
/usr/lib/python3.13/pkgutil.py:528: in resolve_name
    result = getattr(result, p)
             ^^^^^^^^^^^^^^^^^^
E   AttributeError: module 'otm.cli' has no attribute 'os'
_____________________ ERROR at setup of test_done_command ______________________
tests/test_cli.py:17: in mock_home_dir
    mocker.patch('otm.cli.os.path.expanduser', side_effect=mock_expanduser)
.venv/lib/python3.13/site-packages/pytest_mock/plugin.py:440: in __call__
    return self._start_patch(
.venv/lib/python3.13/site-packages/pytest_mock/plugin.py:258: in _start_patch
    mocked: MockType = p.start()
                       ^^^^^^^^^
/usr/lib/python3.13/unittest/mock.py:1654: in start
    result = self.__enter__()
             ^^^^^^^^^^^^^^^^
/usr/lib/python3.13/unittest/mock.py:1481: in __enter__
    self.target = self.getter()
                  ^^^^^^^^^^^^^
/usr/lib/python3.13/pkgutil.py:528: in resolve_name
    result = getattr(result, p)
             ^^^^^^^^^^^^^^^^^^
E   AttributeError: module 'otm.cli' has no attribute 'os'
=================================== FAILURES ===================================
___________ TestCLIIntegration.test_query_command_with_direct_query ____________
/home/bryceg/sync/scripts/brydo/tests/test_query_engine.py:291: in test_query_command_with_direct_query
    assert result.exit_code == 0
E   assert 2 == 0
E    +  where 2 = <Result SystemExit(2)>.exit_code
____________ TestCLIIntegration.test_query_command_with_saved_query ____________
/home/bryceg/sync/scripts/brydo/tests/test_query_engine.py:323: in test_query_command_with_saved_query
    assert result.exit_code == 0
E   assert 2 == 0
E    +  where 2 = <Result SystemExit(2)>.exit_code
________ TestCLIIntegration.test_query_command_lists_available_queries _________
/home/bryceg/sync/scripts/brydo/tests/test_query_engine.py:358: in test_query_command_lists_available_queries
    assert result.exit_code == 0
E   assert 2 == 0
E    +  where 2 = <Result SystemExit(2)>.exit_code
_____________ TestCLIIntegration.test_query_command_error_handling _____________
/home/bryceg/sync/scripts/brydo/tests/test_query_engine.py:382: in test_query_command_error_handling
    assert result.exit_code == 0  # Click commands return 0 even for user errors
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   assert 2 == 0
E    +  where 2 = <Result SystemExit(2)>.exit_code
_______________ TestCLIIntegration.test_query_command_no_results _______________
/home/bryceg/sync/scripts/brydo/tests/test_query_engine.py:416: in test_query_command_no_results
    assert result.exit_code == 0
E   assert 2 == 0
E    +  where 2 = <Result SystemExit(2)>.exit_code
=========================== short test summary info ============================
FAILED tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_direct_query
FAILED tests/test_query_engine.py::TestCLIIntegration::test_query_command_with_saved_query
FAILED tests/test_query_engine.py::TestCLIIntegration::test_query_command_lists_available_queries
FAILED tests/test_query_engine.py::TestCLIIntegration::test_query_command_error_handling
FAILED tests/test_query_engine.py::TestCLIIntegration::test_query_command_no_results
ERROR tests/test_cli.py::test_init_command - AttributeError: module 'otm.cli'...
ERROR tests/test_cli.py::test_process_command - AttributeError: module 'otm.c...
ERROR tests/test_cli.py::test_done_command - AttributeError: module 'otm.cli'...
==================== 5 failed, 90 passed, 3 errors in 0.47s ====================

```
