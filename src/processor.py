# src/processor.py
"""
Contains Processors that apply logic and transformations to a list of tasks.
"""
import logging
from typing import List
from datetime import date
# NOTE: Removed unused imports for now, will add back dateutil when logic is complete
from src.task import Task

logger = logging.getLogger(__name__)

class RecurrenceProcessor:
    """
    Handles spawning of new tasks based on recurrence rules.
    (This is a placeholder and will be fully implemented next)
    """
    def process(self, tasks: List[Task]) -> List[Task]:
        logger.info("Skipping recurrence processing (not fully implemented).")
        return [] # Return an empty list of new tasks for now


class NumberingProcessor:
    """
    A processor to handle assigning the first available numbers to unnumbered tasks.
    """
    def process(self, tasks: List[Task]):
        logger.info("Assigning numbers to new tasks...")
        used_numbers = {task.number for task in tasks if task.number is not None}
        next_number = 1
        for task in tasks:
            if task.number is None:
                while next_number in used_numbers:
                    next_number += 1
                task.number = next_number
                used_numbers.add(next_number)
                logger.info(f"Assigned recycled number {next_number} to task: '{task.description}'")

class ProjectProcessor:
    def process(self, tasks: List[Task]):
        logger.info("Applying project blocking statuses...")
        for task in tasks:
            if task.children and any(not child.is_completed for child in task.children):
                if "@@blocked" not in task.virtual_tags: task.virtual_tags.append("@@blocked")
            if task.parent and not task.is_completed:
                if "@@blocking" not in task.virtual_tags: task.virtual_tags.append("@@blocking")

class StatusProcessor:
    def process(self, tasks: List[Task]):
        logger.info("Applying virtual status tags...")
        today = date.today()
        for task in tasks:
            if task.due_date:
                if task.due_date < today: task.virtual_tags.append("@@overdue")
                elif task.due_date == today: task.virtual_tags.append("@@due")
                else: task.virtual_tags.append("@@upcoming")
            if task.start_date and task.start_date > today: task.virtual_tags.append("@@notyet")
            raw_stripped = task.raw_line.lstrip()
            if raw_stripped.startswith('w '):
                task.virtual_tags.append("@@waiting")
                if task.description.startswith('w '): task.description = task.description[2:].lstrip()
            if raw_stripped.startswith('n '):
                task.virtual_tags.append("@@no")
                if task.description.startswith('n '): task.description = task.description[2:].lstrip()
