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
        colorized_line = display.colorize_task_line(task, task.description)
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
        colorized_line = display.colorize_task_line(task, task.description)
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
        colorized_line = display.colorize_task_line(task, task.description)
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
