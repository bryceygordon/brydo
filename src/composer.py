# src/composer.py
"""
Contains the Composer class for converting Task objects back into strings.
"""
import logging
from typing import List
from src.task import Task

logger = logging.getLogger(__name__)

class Composer:
    """
    Composes a list of Task objects back into a list of strings for file writing.
    """
    def compose_lines(self, tasks: List[Task]) -> List[str]:
        """
        Converts a list of Task objects into their string representations.

        Args:
            tasks (List[Task]): A list of sorted Task objects.

        Returns:
            List[str]: A list of strings ready to be written to the todo file.
        """
        lines = []
        for task in tasks:
            lines.append(self._compose_line(task))
        
        logger.info(f"Composed {len(lines)} lines.")
        return lines

    def _compose_line(self, task: Task) -> str:
        """
        Formats a single Task object into its string representation.
        
        The format is assembled in a specific order to maintain consistency.
        """
        parts = []

        # 1. Completion marker
        if task.is_completed:
            parts.append("x")
        
        # 2. Task number
        if task.number is not None:
            parts.append(str(task.number))
            
        # 3. Description
        parts.append(task.description)
        
        # 4. Tags
        if task.tags:
            formatted_tags = [f"@{tag}" for tag in task.tags]
            parts.append(" ".join(formatted_tags))
            
        # 5. Priority - ONLY if priority is greater than 0
        if task.priority > 0:
            parts.append(f"p:{task.priority}")
            
        # 6. Dates
        if task.creation_date:
            parts.append(f"c:{task.creation_date.strftime('%Y-%m-%d')}")
        if task.start_date:
            parts.append(f"s:{task.start_date.strftime('%Y-%m-%d')}")
        if task.due_date:
            parts.append(f"d:{task.due_date.strftime('%Y-%m-%d')}")

        # Join all parts with a space
        line = " ".join(parts)
        
        # Prepend indentation
        indent = "    " * task.indentation_level
        
        return f"{indent}{line}"
