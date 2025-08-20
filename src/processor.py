# src/processor.py
"""
Contains Processors that apply logic and transformations to a list of tasks.
"""
import logging
from typing import List
from datetime import date
from src.task import Task

logger = logging.getLogger(__name__)

class NumberingProcessor:
    """
    A processor to handle assigning numbers to unnumbered tasks.
    """
    def process(self, tasks: List[Task]):
        """
        Assigns sequential numbers to tasks that do not have one.
        """
        logger.info("Assigning numbers to new tasks...")
        
        # Find the highest existing number
        max_number = 0
        for task in tasks:
            if task.number is not None and task.number > max_number:
                max_number = task.number
        
        # Assign new numbers sequentially
        next_number = max_number + 1
        for task in tasks:
            if task.number is None:
                task.number = next_number
                logger.info(f"Assigned number {next_number} to task: '{task.description}'")
                next_number += 1

class ProjectProcessor:
    # ... (this class remains the same)
    def process(self, tasks: List[Task]):
        logger.info("Applying project blocking statuses...")
        for task in tasks:
            if task.children and any(not child.is_completed for child in task.children):
                if "@@blocked" not in task.virtual_tags:
                    task.virtual_tags.append("@@blocked")
            if task.parent and not task.is_completed:
                if "@@blocking" not in task.virtual_tags:
                    task.virtual_tags.append("@@blocking")

class StatusProcessor:
    # ... (this class remains the same)
    def process(self, tasks: List[Task]):
        logger.info("Applying virtual status tags...")
        today = date.today()
        for task in tasks:
            if task.due_date:
                if task.due_date < today: task.virtual_tags.append("@@overdue")
                elif task.due_date == today: task.virtual_tags.append("@@due")
                else: task.virtual_tags.append("@@upcoming")
            if task.start_date and task.start_date > today:
                task.virtual_tags.append("@@notyet")
            raw_stripped = task.raw_line.lstrip()
            if raw_stripped.startswith('w '):
                task.virtual_tags.append("@@waiting")
                if task.description.startswith('w '): task.description = task.description[2:].lstrip()
            if raw_stripped.startswith('n '):
                task.virtual_tags.append("@@no")
                if task.description.startswith('n '): task.description = task.description[2:].lstrip()
