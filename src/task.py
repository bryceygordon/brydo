# src/task.py
"""
Defines the Task class, which represents a single to-do item.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List, Dict

@dataclass
class Task:
    # ... (most attributes are the same)
    raw_line: str
    description: str
    number: Optional[int] = None
    is_completed: bool = False
    priority: int = 0
    creation_date: Optional[date] = None
    due_date: Optional[date] = None
    start_date: Optional[date] = None
    tags: List[str] = field(default_factory=list)
    virtual_tags: List[str] = field(default_factory=list)
    
    # --- RECURRENCE REFACTOR ---
    is_ghost: bool = False # Is this a recurring template?
    recurrence: Optional[Dict[str, str]] = None # Parsed key-value pairs
    next_recurrence_date: Optional[date] = None # The 'rd:' value

    # Project/Subtask Information
    indentation_level: int = 0
    parent: Optional['Task'] = None
    children: List['Task'] = field(default_factory=list)

    def __repr__(self):
        # ... (this function remains the same)
        num = f"#{self.number}" if self.number else ""
        status = "[x]" if self.is_completed else "[ ]"
        prefix = "GHOST " if self.is_ghost else ""
        return f"<Task {prefix}{status}{num} '{self.description[:30]}...'>"
