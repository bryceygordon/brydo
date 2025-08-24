# src/task.py
"""
Defines the Task class, which represents a single to-do item.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List, Dict

@dataclass
class Task:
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
    
    is_ghost: bool = False
    recurrence: Optional[Dict[str, str]] = None
    next_recurrence_date: Optional[date] = None

    indentation_level: int = 0
    parent: Optional['Task'] = None
    children: List['Task'] = field(default_factory=list)

    is_constructor: bool = False
    is_no_task: bool = False
    postpone_rule: Optional[str] = None

    def __repr__(self):
        num = f"#{self.number}" if self.number else ""
        status = "[x]" if self.is_completed else "[ ]"
        prefix = "GHOST " if self.is_ghost else ""
        constructor_prefix = "CONSTRUCTOR " if self.is_constructor else ""
        return f"<Task {constructor_prefix}{prefix}{status}{num} '{self.description[:30]}...'>"
