# src/composer.py
import logging
from typing import List
from otm.task import Task
logger = logging.getLogger(__name__)
class Composer:
    def compose_lines(self, tasks: List[Task]) -> List[str]:
        lines = []
        for task in tasks:
            lines.append(self._compose_line(task))
        logger.info(f"Composed {len(lines)} lines.")
        return lines
    def _compose_line(self, task: Task) -> str:
        parts = []
        if task.is_completed:
            parts.append("x")
        if task.number is not None:
            parts.append(str(task.number))
        parts.append(task.description)
        if task.tags:
            parts.append(" ".join([f"@{tag}" for tag in task.tags]))
        if task.priority > 0:
            parts.append(f"p:{task.priority}")
        if task.creation_date:
            parts.append(f"c:{task.creation_date.strftime('%Y-%m-%d')}")
        if task.start_date:
            parts.append(f"s:{task.start_date.strftime('%Y-%m-%d')}")
        if task.due_date:
            parts.append(f"d:{task.due_date.strftime('%Y-%m-%d')}")
        line = " ".join(parts)
        indent = "    " * task.indentation_level
        return f"{indent}{line}"
