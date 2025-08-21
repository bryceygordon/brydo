# src/sorter.py
"""
Contains the Sorter class for ordering tasks.
"""
import logging
from typing import List
from datetime import date
# --- CORRECTED IMPORT ---
from otm.task import Task

logger = logging.getLogger(__name__)

class Sorter:
    """
    Sorts a list of Task objects based on a defined set of rules.
    """
    def sort_tasks(self, tasks: List[Task]) -> List[Task]:
        """
        Sorts tasks by priority (desc), due date (asc), and creation date (asc).
        """
        logger.info("Sorting tasks...")
        sorted_list = sorted(
            tasks,
            key=lambda t: (
                -t.priority,
                t.due_date or date.max,
                t.creation_date or date.max,
                t.number if t.number is not None else float('inf')
            )
        )
        logger.info("Tasks sorted successfully.")
        return sorted_list
