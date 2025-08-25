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
        
        # ADD THESE LINES - Recurrence serialization
        if task.recurrence:
            # Serialize recurrence back to r:key=value;key=value format
            recurrence_parts = [f"{k}={v}" for k, v in task.recurrence.items()]
            main_parts.append(f"r:{';'.join(recurrence_parts)}")
        
        if task.next_recurrence_date:
            main_parts.append(f"rd:{task.next_recurrence_date.strftime('%Y-%m-%d')}")

        # Conditionally append virtual tags
        if self.config.get('expose_virtual_tags', False):
            if task.virtual_tags:
                main_parts.extend(task.virtual_tags)

        # 3. Join main parts with spaces and combine with indentation
        return indentation + " ".join(main_parts)

    def compose_lines(self, tasks: List[Task]) -> List[str]:
        """Composes a list of tasks into a list of strings."""
        return [self.compose_line(task) for task in tasks]
