# src/processor.py
"""
Contains Processors that apply logic and transformations to a list of tasks.
"""
import logging
from typing import List
from datetime import date
from src.task import Task

logger = logging.getLogger(__name__)

class ProjectProcessor:
    """
    A processor to handle project-related logic, such as blocking statuses.
    """
    def process(self, tasks: List[Task]):
        """
        Applies blocking statuses to tasks based on their hierarchy.
        """
        logger.info("Applying project blocking statuses...")
        for task in tasks:
            if task.children and any(not child.is_completed for child in task.children):
                if "@@blocked" not in task.virtual_tags:
                    task.virtual_tags.append("@@blocked")
            
            if task.parent and not task.is_completed:
                if "@@blocking" not in task.virtual_tags:
                    task.virtual_tags.append("@@blocking")


class StatusProcessor:
    """
    A processor to handle status-related logic, like virtual tags from dates or prefixes.
    """
    def process(self, tasks: List[Task]):
        """
        Applies virtual tags and processes status prefixes.
        """
        logger.info("Applying virtual status tags...")
        today = date.today()

        for task in tasks:
            # --- Date-based Statuses ---
            if task.due_date:
                if task.due_date < today:
                    task.virtual_tags.append("@@overdue")
                elif task.due_date == today:
                    task.virtual_tags.append("@@due")
                else:
                    task.virtual_tags.append("@@upcoming")
            
            if task.start_date and task.start_date > today:
                task.virtual_tags.append("@@notyet")

            # --- Prefix-based Statuses ---
            # Note: We check the raw_line to see the original user input
            raw_stripped = task.raw_line.lstrip()
            
            if raw_stripped.startswith('w '):
                task.virtual_tags.append("@@waiting")
                # Clean the description
                if task.description.startswith('w '):
                    task.description = task.description[2:].lstrip()

            if raw_stripped.startswith('n '):
                task.virtual_tags.append("@@no")
                if task.description.startswith('n '):
                    task.description = task.description[2:].lstrip()
