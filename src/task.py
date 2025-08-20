# src/task.py
"""
Defines the Task class, which represents a single to-do item.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List

@dataclass
class Task:
    """
    A structured representation of a single to-do item.
    """
    # Core Attributes
    raw_line: str
    description: str
    
    # Metadata
    number: Optional[int] = None
    is_completed: bool = False
    priority: int = 0
    
    # Date Information
    creation_date: Optional[date] = None
    due_date: Optional[date] = None
    start_date: Optional[date] = None
    
    # Tags & Recurrence
    tags: List[str] = field(default_factory=list)
    virtual_tags: List[str] = field(default_factory=list)
    recurrence_rule: Optional[str] = None
    
    # Project/Subtask Information
    indentation_level: int = 0
    parent: Optional['Task'] = None
    children: List['Task'] = field(default_factory=list)

    def __repr__(self):
        """
        Provides a developer-friendly representation of the Task object.
        """
        num = f"#{self.number}" if self.number else ""
        status = "[x]" if self.is_completed else "[ ]"
        return f"<Task {status}{num} '{self.description[:30]}...'>"
