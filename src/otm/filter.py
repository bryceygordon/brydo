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
