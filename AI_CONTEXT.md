## Current Phase: Feature 7.4 - Advanced Display System

## Current Feature: Rich terminal output with configurable colorization and tag inheritance.

## Recent Commits:
```
- 9432a15 feat: feat(display): implement advanced display system (6 hours ago)
- c7e01b4 fix: fix(core, parser): resolve archiving and parsing test failures,This commit addresses two critical test failures and improves core processing logic. The `ArchiveProcessor` is now correctly instantiated and executed within `process_tasks`, allowing for configurable archiving of completed tasks. This resolves the failure in `test_configurable_archive_path`.A faulty assertion in `test_parser_strips_tags_from_middle_of_string_correctly` has been corrected to align with the parser's correct behavior.Refactors `process_tasks` to eliminate a redundant processor loop, improving efficiency and preventing tasks from being processed twice (7 hours ago)
- 2b504e7 fix: fix(core, parser): resolve archiving and parsing test failures (7 hours ago)
- c64336b feat: project mananager 1 (22 hours ago)
- 5632b7a feat: fully ghost task implementation (22 hours ago)
```

## Active Files:

### tests/test_display_system.py
```python
"""
Tests for Feature 7.4: Advanced Display System
- Tag Inheritance
- Color Configuration
- Virtual Tag Exposure
"""
import pytest
from otm.task import Task
from otm.filter import TagFilter
from otm.display import ColorizedDisplay

class TestTagInheritance:
    """Tests the tag inheritance system for filtering."""

    @pytest.fixture
    def tag_inheritance_config(self):
        """Provides a sample tag inheritance configuration."""
        return {
            'computer': ['internet', 'email', 'scripting'],
            'home': ['yard', 'kitchen', 'house']
        }

    @pytest.fixture
    def sample_tasks_for_filtering(self):
        """Provides a list of tasks with various tags."""
        return [
            Task(raw_line="Task with parent tag @computer", description="Task with parent tag @computer", tags=['computer']),
            Task(raw_line="Task with child tag @email", description="Task with child tag @email", tags=['email']),
            Task(raw_line="Another child tag task @scripting", description="Another child tag task @scripting", tags=['scripting']),
            Task(raw_line="Task with unrelated tag @work", description="Task with unrelated tag @work", tags=['work']),
            Task(raw_line="Task with another parent @home", description="Task with another parent @home", tags=['home']),
            Task(raw_line="Child of home @yard", description="Child of home @yard", tags=['yard'])
        ]

    def test_filtering_by_parent_tag_includes_children(self, tag_inheritance_config, sample_tasks_for_filtering):
        """
        Filtering by a parent tag (e.g., 'computer') should return tasks
        with that tag AND tasks with any of its child tags (e.g., 'email').
        """
        tag_filter = TagFilter(tag_inheritance_config)
        filtered_tasks = tag_filter.filter(sample_tasks_for_filtering, 'computer')
        descriptions = {t.description for t in filtered_tasks}
        assert len(filtered_tasks) == 3
        assert "Task with parent tag @computer" in descriptions
        assert "Task with child tag @email" in descriptions
        assert "Another child tag task @scripting" in descriptions
        assert "Task with unrelated tag @work" not in descriptions

    def test_private_tagged_children_are_excluded(self, tag_inheritance_config):
        """
        A child task marked with @private should be excluded from the parent filter.
        """
        tasks = [
            Task(raw_line="Public email task", description="Public email task", tags=['email', 'work']),
            Task(raw_line="Private email task", description="Private email task", tags=['email', 'private'])
        ]
        tag_filter = TagFilter(tag_inheritance_config)
        filtered_tasks = tag_filter.filter(tasks, 'computer')
        assert len(filtered_tasks) == 1
        assert filtered_tasks[0].description == "Public email task"


class TestColorConfiguration:
    """Tests the colorization of tasks based on configuration."""

    def test_task_with_configured_tag_is_colorized(self):
        """
        A task with a tag defined in the color config should be wrapped in
        the correct ANSI color codes.
        """
        RED = "\033[31m"
        RESET = "\033[0m"
        task = Task(raw_line="A task with @work tag", description="A task with @work tag", tags=['work'])
        color_config = {'tags': {'work': 'red'}}
        display = ColorizedDisplay(color_config)
        colorized_line = display.colorize_task(task)
        assert colorized_line.startswith(RED)
        assert colorized_line.endswith(RESET)
        assert "A task with @work tag" in colorized_line

    def test_color_hierarchy_applies_highest_priority_color(self):
        """
        If a task has multiple tags with colors, the one from the highest-priority
        virtual tag should be used for the whole line.
        """
        YELLOW = "\033[33m"
        RESET = "\033[0m"  # Corrected typo here
        task = Task(
            raw_line="Due task @work",
            description="Due task @work",
            tags=['work'],
            virtual_tags=['@@due']
        )
        color_config = {
            'tags': { 'work': 'red' },
            'virtual_tags': { '@@due': 'yellow' }
        }
        display = ColorizedDisplay(color_config)
        colorized_line = display.colorize_task(task)
        assert colorized_line.startswith(YELLOW)
        assert colorized_line.endswith(RESET)
        assert "Due task @work" in colorized_line

    def test_priority_color_overrides_regular_tag_color(self):
        """
        A color defined for a priority level should override a regular tag color.
        """
        BRIGHT_RED = "\033[91m"
        RESET = "\033[0m"
        task = Task(
            raw_line="Urgent task @work p:4",
            description="Urgent task @work p:4",
            tags=['work'],
            priority=4
        )
        color_config = {
            'tags': { 'work': 'red' },
            'priorities': {
                'high': 'bright_red',
                'medium': 'yellow',
                'low': 'white'
            }
        }
        display = ColorizedDisplay(color_config)
        colorized_line = display.colorize_task(task)
        assert colorized_line.startswith(BRIGHT_RED)
        assert colorized_line.endswith(RESET)


class TestVirtualTagExposure:
    """Tests the conditional display of virtual tags."""

    def test_virtual_tags_are_exposed_when_configured(self):
        """
        If `expose_virtual_tags` is true, virtual tags should be appended
        to the composed task line.
        """
        # Arrange
        from otm.composer import Composer
        from otm.task import Task

        task = Task(
            raw_line="A task with a virtual tag",
            description="A task with a virtual tag",
            virtual_tags=['@@due', '@@child']
        )
        # In a real scenario, this would come from the Config object.
        # We pass it directly to the composer for this test.
        config = {'expose_virtual_tags': True}
        composer = Composer(config)

        # Act
        composed_line = composer.compose_line(task)

        # Assert
        assert "@@due" in composed_line
        assert "@@child" in composed_line

    def test_virtual_tags_are_hidden_when_configured(self):
        """
        If `expose_virtual_tags` is false, virtual tags should not be
        appended to the composed task line.
        """
        # Arrange
        from otm.composer import Composer
        from otm.task import Task

        task = Task(
            raw_line="A task with a virtual tag",
            description="A task with a virtual tag",
            virtual_tags=['@@due', '@@child']
        )
        config = {'expose_virtual_tags': False}
        composer = Composer(config)

        # Act
        composed_line = composer.compose_line(task)

        # Assert
        assert "@@due" not in composed_line
        assert "@@child" not in composed_line

```

### src/otm/filter.py
```python
from typing import List, Dict
from otm.task import Task

class TagFilter:
    """
    Implements tag inheritance for filtering.
    """

    def __init__(self, inheritance_config: Dict[str, List[str]]):
        """
        Initializes the filter with the tag hierarchy.

        Args:
            inheritance_config: A dict where keys are parent tags and
                                values are lists of child tags.
        """
        self.config = inheritance_config

    def filter(self, tasks: List[Task], tag: str) -> List[Task]:
        """
        Filters a list of tasks based on a parent tag and its children,
        excluding any tasks marked as 'private'.

        Args:
            tasks: The list of tasks to filter.
            tag: The parent tag to filter by.

        Returns:
            A new list of tasks that match the parent tag or any of its children.
        """
        child_tags = self.config.get(tag, [])
        allowed_tags = set([tag] + child_tags)

        # First, find all tasks that match the parent or child tags.
        matched_tasks = [
            task for task in tasks
            if task.tags and not set(task.tags).isdisjoint(allowed_tags)
        ]

        # Now, from that list, exclude any tasks that have the 'private' tag.
        return [
            task for task in matched_tasks
            if 'private' not in task.tags
        ]

```

### src/otm/display.py
```python
from typing import Dict
from otm.task import Task

class ColorizedDisplay:
    """Handles color output for tasks based on configuration."""

    COLORS = {
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        "grey": "\033[90m",
        "bright_red": "\033[91m",
        "reset": "\033[0m",
    }

    # This hierarchy is checked in order. The first match wins.
    COLOR_HIERARCHY = [
        '@@no', '@@notyet', '@@blocked', '@@waiting',
        '@@overdue', '@@due', '@@upcoming'
    ]

    def __init__(self, color_config: Dict):
        self.tag_colors = color_config.get('tags', {})
        self.virtual_tag_colors = color_config.get('virtual_tags', {})
        self.priority_colors = color_config.get('priorities', {})

    def _get_color_code(self, color_name: str) -> str:
        """Safely gets a color code from the COLORS map."""
        return self.COLORS.get(color_name)

    def colorize_task(self, task: Task) -> str:
        """
        Applies ANSI color codes to a task's description based on a
        defined tag and priority hierarchy.
        """
        color_to_apply = None

        # 1. Check for high-priority virtual tags first.
        if task.virtual_tags:
            for vtag in self.COLOR_HIERARCHY:
                if vtag in task.virtual_tags and vtag in self.virtual_tag_colors:
                    color_to_apply = self.virtual_tag_colors[vtag]
                    break

        # 2. If no virtual tag color, check for priority.
        if not color_to_apply and task.priority > 0:
            if task.priority >= 4 and 'high' in self.priority_colors:
                color_to_apply = self.priority_colors['high']
            elif task.priority >= 2 and 'medium' in self.priority_colors:
                color_to_apply = self.priority_colors['medium']
            elif 'low' in self.priority_colors:
                color_to_apply = self.priority_colors['low']

        # 3. If still no color, check regular tags.
        if not color_to_apply and task.tags:
            for tag in task.tags:
                if tag in self.tag_colors:
                    color_to_apply = self.tag_colors[tag]
                    break

        # Apply the determined color, if any.
        if color_to_apply:
            color_code = self._get_color_code(color_to_apply)
            if color_code:
                return f"{color_code}{task.description}{self.COLORS['reset']}"

        # 4. Return the raw description if no color mapping is found.
        return task.description


from typing import List
from otm.composer import Composer

def display_tasks(tasks: List[Task]):
    """
    Prints a list of tasks to the console.

    Note: This is a basic implementation to fix a regression.
    It does not yet use the new colorization features.
    """
    # For now, we don't have access to the config here, so we use a
    # default composer.
    composer = Composer()
    composed_lines = composer.compose_lines(tasks)
    for line in composed_lines:
        print(line)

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

            if tags_content: self.tags_config = yaml.safe_load('\n'.join(tags_content)) or {}
            if aliases_content: self.aliases_config = yaml.safe_load('\n'.join(aliases_content)) or {}
            if constructors_content: self.constructors_config = yaml.safe_load('\n'.join(constructors_content)) or {}
            if defaults_content: self.defaults_config = yaml.safe_load('\n'.join(defaults_content)) or {}
            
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
            # For ghosts, it's okay if the section doesn't exist.
            if section_name != 'ghosts':
                logger.warning(f"Section '{section_name}' not found in the file.")
            return []
        section_content = match.group(1).strip().split('\n')
        if is_yaml:
            return [line for line in section_content if not line.strip().startswith('#')]
        return section_content

```

### src/otm/composer.py
```python
from typing import Dict, List, Optional
from otm.task import Task

class Composer:
    """Composes Task objects back into their string representation."""

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}

    def compose_line(self, task: Task) -> str:
        """
        Composes a single task into its full string representation.
        """
        # 1. Handle indentation separately
        indentation = "    " * task.indentation_level if task.indentation_level > 0 else ""

        # 2. Collect all other parts
        main_parts = []
        if task.is_completed:
            main_parts.append("x")
        if task.number:
            main_parts.append(str(task.number))

        main_parts.append(task.description)

        if task.tags:
            main_parts.extend([f"@{tag}" for tag in task.tags])

        if task.priority > 0:
            main_parts.append(f"p:{task.priority}")
        if task.creation_date:
            main_parts.append(f"c:{task.creation_date.strftime('%Y-%m-%d')}")
        if task.start_date:
            main_parts.append(f"s:{task.start_date.strftime('%Y-%m-%d')}")
        if task.due_date:
            main_parts.append(f"d:{task.due_date.strftime('%Y-%m-%d')}")

        # Conditionally append virtual tags
        if self.config.get('expose_virtual_tags', False):
            if task.virtual_tags:
                main_parts.extend(task.virtual_tags)

        # 3. Join main parts with spaces and combine with indentation
        return indentation + " ".join(main_parts)

    def compose_lines(self, tasks: List[Task]) -> List[str]:
        """Composes a list of tasks into a list of strings."""
        return [self.compose_line(task) for task in tasks]

```

## Test Results:
```
============================= test session starts ==============================
platform linux -- Python 3.13.7, pytest-8.4.0, pluggy-1.6.0 -- /home/bryceg/sync/scripts/brydo/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/bryceg/sync/scripts/brydo
configfile: pyproject.toml
plugins: mock-3.14.0
collecting ... collected 57 items

tests/test_advanced_features.py::test_alias_expansion PASSED             [  1%]
tests/test_cli.py::test_init_command PASSED                              [  3%]
tests/test_cli.py::test_process_command PASSED                           [  5%]
tests/test_cli.py::test_done_command PASSED                              [  7%]
tests/test_composer.py::test_compose_line PASSED                         [  8%]
tests/test_config.py::test_config_loads_successfully PASSED              [ 10%]
tests/test_config.py::test_config_raises_error_if_file_not_found PASSED  [ 12%]
tests/test_constructors.py::test_constructor_applies_attributes_to_children PASSED [ 14%]
tests/test_constructors.py::test_defined_constructor_is_parsed PASSED    [ 15%]
tests/test_constructors.py::test_named_constructor_applies_attributes PASSED [ 17%]
tests/test_constructors.py::test_named_constructor_prepends_string PASSED [ 19%]
tests/test_display_system.py::TestTagInheritance::test_filtering_by_parent_tag_includes_children PASSED [ 21%]
tests/test_display_system.py::TestTagInheritance::test_private_tagged_children_are_excluded PASSED [ 22%]
tests/test_display_system.py::TestColorConfiguration::test_task_with_configured_tag_is_colorized PASSED [ 24%]
tests/test_display_system.py::TestColorConfiguration::test_color_hierarchy_applies_highest_priority_color PASSED [ 26%]
tests/test_display_system.py::TestColorConfiguration::test_priority_color_overrides_regular_tag_color PASSED [ 28%]
tests/test_display_system.py::TestVirtualTagExposure::test_virtual_tags_are_exposed_when_configured PASSED [ 29%]
tests/test_display_system.py::TestVirtualTagExposure::test_virtual_tags_are_hidden_when_configured PASSED [ 31%]
tests/test_end_to_end.py::test_full_process_run PASSED                   [ 33%]
tests/test_ghost_children_comprehensive.py::test_ghost_processor_with_list_children PASSED [ 35%]
tests/test_ghost_children_comprehensive.py::test_direct_ghost_processor_children PASSED [ 36%]
tests/test_ghost_integration.py::test_full_ghost_workflow PASSED         [ 38%]
tests/test_ghost_integration.py::test_child_date_adjustment PASSED       [ 40%]
tests/test_ghost_processor.py::test_ghost_processor_moves_recurring_task_to_ghost PASSED [ 42%]
tests/test_ghost_processor.py::test_ghost_processor_spawns_if_due_today PASSED [ 43%]
tests/test_ghost_processor.py::test_ghost_processor_with_todo_file PASSED [ 45%]
tests/test_ghost_processor.py::test_ghost_children_spawn_with_parent PASSED [ 47%]
tests/test_ghost_processor.py::test_child_dates_adjust_relative_to_parent PASSED [ 49%]
tests/test_lock.py::test_lock_acquire_and_release PASSED                 [ 50%]
tests/test_numbering_processor.py::test_number_recycling PASSED          [ 52%]
tests/test_parser.py::test_parser_handles_basic_tasks PASSED             [ 54%]
tests/test_parser.py::test_parser_strips_tags_from_middle_of_string_correctly PASSED [ 56%]
tests/test_parser_attributes.py::test_parser_handles_task_numbers PASSED [ 57%]
tests/test_postpone_processor.py::test_postpone_task_with_default_duration PASSED [ 59%]
tests/test_project_management.py::TestCascadeCompletion::test_parent_completion_cascades_to_children PASSED [ 61%]
tests/test_project_management.py::TestCascadeCompletion::test_cascade_completion_adds_completed_tag PASSED [ 63%]
tests/test_project_management.py::TestProjectVirtualTags::test_parent_gets_project_virtual_tag PASSED [ 64%]
tests/test_project_management.py::TestProjectVirtualTags::test_children_get_child_virtual_tag PASSED [ 66%]
tests/test_project_management.py::TestDirectProcessorFunctionality::test_cascade_completion_processor_directly PASSED [ 68%]
tests/test_projects.py::test_project_hierarchy_parsing PASSED            [ 70%]
tests/test_recurrence.py::test_recurrence_spawning_and_updating PASSED   [ 71%]
tests/test_segregation_archiving.py::TestArchiveProcessor::test_completed_tasks_move_to_done_file PASSED [ 73%]
tests/test_segregation_archiving.py::TestArchiveProcessor::test_archive_adds_done_tag_with_date PASSED [ 75%]
tests/test_segregation_archiving.py::TestArchiveProcessor::test_archive_preserves_task_hierarchy PASSED [ 77%]
tests/test_segregation_archiving.py::TestArchiveProcessor::test_configurable_archive_path PASSED [ 78%]
tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_move_to_no_section PASSED [ 80%]
tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_delete_associated_ghosts PASSED [ 82%]
tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_maintain_numbers PASSED [ 84%]
tests/test_segregation_archiving.py::TestGhostVirtualTags::test_ghost_section_tasks_get_ghost_tag PASSED [ 85%]
tests/test_segregation_archiving.py::TestGhostVirtualTags::test_regular_tasks_dont_get_ghost_tag PASSED [ 87%]
tests/test_segregation_archiving.py::TestSectionManagement::test_missing_sections_created_automatically PASSED [ 89%]
tests/test_segregation_archiving.py::TestSectionManagement::test_section_order_maintained PASSED [ 91%]
tests/test_segregation_archiving.py::TestDirectProcessorFunctionality::test_archive_processor_directly PASSED [ 92%]
tests/test_segregation_archiving.py::TestDirectProcessorFunctionality::test_no_task_processor_directly PASSED [ 94%]
tests/test_sorter.py::test_task_sorting_logic PASSED                     [ 96%]
tests/test_status_processor.py::test_date_based_statuses PASSED          [ 98%]
tests/test_task.py::test_task_instantiation PASSED                       [100%]

============================== 57 passed in 0.22s ==============================

```
