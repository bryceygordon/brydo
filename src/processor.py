# src/processor.py
"""
Contains Processors that apply logic and transformations to a list of tasks.
"""
import logging
from typing import List, Dict
from datetime import date, datetime, time, timedelta
from dateutil.rrule import rrulestr
from src.task import Task

logger = logging.getLogger(__name__)


class AliasProcessor:
    """
    Expands aliases in tasks.
    """
    def __init__(self, aliases: Dict):
        self.aliases = aliases.get('aliases', {}) if aliases else {}
        # Flatten the list of dicts into a single dict
        self.alias_map = {k: v for d in self.aliases for k, v in d.items()} if self.aliases else {}


    def process(self, tasks: List[Task]):
        if not self.alias_map:
            return
        
        logger.info("Applying aliases...")
        for task in tasks:
            if task.recurrence and task.recurrence.get("rule") in self.alias_map:
                rule_key = task.recurrence.get("rule")
                expansion = self.alias_map[rule_key]
                logger.info(f"Expanding alias '{rule_key}' to '{expansion}'")
                # Simple rule becomes a dict
                try:
                    task.recurrence = dict(item.split("=") for item in expansion.split(";"))
                except ValueError:
                    logger.warning(f"Invalid alias expansion format: '{expansion}'")


class ConstructorProcessor:
    """
    Finds and applies constructors to nested tasks.
    """
    def process(self, tasks: List[Task]):
        logger.info("Applying constructors...")
        constructors = {}
        tasks_to_remove = []

        # First pass: find and parse constructor definitions
        for i, task in enumerate(tasks):
            if task.description.startswith('$ '):
                # This is a constructor definition
                name_match = re.search(r'\$ name:(\S+)', task.description)
                if name_match:
                    name = name_match.group(1)
                    # Extract properties from the constructor task
                    properties = {
                        "str": task.description.split(name_match.group(0))[-1].strip(),
                        "tags": task.tags,
                        "priority": task.priority
                        # More properties can be added here
                    }
                    constructors[name] = properties
                    
                    # Apply properties to children
                    for child in task.children:
                        child.description = f"{properties['str']} {child.description}".strip()
                        child.tags.extend(properties['tags'])
                    
                    tasks_to_remove.append(task)
        
        # This part of the logic is complex and will be built upon.
        # For now, we just identify them.
        if tasks_to_remove:
             logger.info(f"Identified {len(tasks_to_remove)} constructors.")


# ... (Other processors remain the same)
class RecurrenceProcessor:
    def process(self, tasks: List[Task]) -> List[Task]:
        # ... (implementation from before)
        return []

class NumberingProcessor:
    def process(self, tasks: List[Task]):
        # ... (implementation from before)
        pass

class ProjectProcessor:
    def process(self, tasks: List[Task]):
        # ... (implementation from before)
        pass

class StatusProcessor:
    def process(self, tasks: List[Task]):
        # ... (implementation from before)
        pass
