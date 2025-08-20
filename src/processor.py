# src/processor.py
"""
Contains Processors that apply logic and transformations to a list of tasks.
"""
import logging
from typing import List
from src.task import Task

logger = logging.getLogger(__name__)

class ProjectProcessor:
    """
    A processor to handle project-related logic, such as blocking statuses.
    """
    def process(self, tasks: List[Task]):
        """
        Applies blocking statuses to tasks based on their hierarchy.

        Args:
            tasks (List[Task]): A list of all Task objects.
        """
        logger.info("Applying project blocking statuses...")
        for task in tasks:
            # A task is blocked if it has any uncompleted children
            if task.children and any(not child.is_completed for child in task.children):
                if "@@blocked" not in task.virtual_tags:
                    task.virtual_tags.append("@@blocked")
            
            # A task is a blocking task if it's not completed and has a parent
            if task.parent and not task.is_completed:
                if "@@blocking" not in task.virtual_tags:
                    task.virtual_tags.append("@@blocking")
