# src/processor.py
"""
Contains Processors that apply logic and transformations to a list of tasks.
"""
import logging
import re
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
        self.aliases = aliases.get('aliases', []) if aliases else []
        self.alias_map = {k: v for d in self.aliases for k, v in d.items()} if self.aliases else {}

    def process(self, tasks: List[Task]):
        if not self.alias_map:
            return
        logger.info("Applying aliases...")
        for task in tasks:
            # An alias might be on a ghost or a constructor
            if task.recurrence and isinstance(task.recurrence, dict) and task.recurrence.get("rule") in self.alias_map:
                rule_key = task.recurrence.get("rule")
                expansion = self.alias_map[rule_key]
                logger.info(f"Expanding alias '{rule_key}' to '{expansion}' for task '{task.description}'")
                try:
                    # Replace the simple rule with the expanded key-value pairs
                    task.recurrence = dict(item.split("=") for item in expansion.split(";"))
                except ValueError:
                    logger.warning(f"Invalid alias expansion format: '{expansion}'")

class ConstructorProcessor:
    """
    Finds constructor tasks and applies their attributes to their children.
    """
    def process(self, tasks: List[Task]):
        logger.info("Applying constructors...")
        constructors = [task for task in tasks if task.is_constructor]
        
        for constructor in constructors:
            logger.info(f"Processing constructor: '{constructor.description}'")
            for child in constructor.children:
                logger.debug(f"Applying attributes to child: '{child.description}'")
                # Inherit tags (avoiding duplicates)
                for tag in constructor.tags:
                    if tag not in child.tags:
                        child.tags.append(tag)
                
                # Inherit recurrence, but only if the child doesn't have its own
                if constructor.recurrence and not child.recurrence:
                    child.recurrence = constructor.recurrence.copy()


class RecurrenceProcessor:
    """
    Handles spawning of new tasks based on advanced recurrence rules.
    """
    def process(self, tasks: List[Task]) -> List[Task]:
        logger.info("Processing recurring tasks...")
        newly_spawned_tasks = []
        today = date.today()
        ghost_tasks = [task for task in tasks if task.is_ghost and not task.is_completed]

        for ghost in ghost_tasks:
            if ghost.next_recurrence_date is None:
                self._set_initial_recurrence_date(ghost)
            
            if ghost.next_recurrence_date and ghost.next_recurrence_date <= today:
                last_due = ghost.next_recurrence_date
                while last_due <= today:
                    new_task = self._spawn_task(ghost, due_date=last_due)
                    newly_spawned_tasks.append(new_task)
                    next_due = self._calculate_next_occurrence(ghost, from_date=last_due)
                    if next_due == last_due:
                        logger.error(f"Recurrence rule for '{ghost.description}' is not advancing.")
                        break
                    last_due = next_due
                ghost.next_recurrence_date = last_due
        return newly_spawned_tasks

    def _spawn_task(self, ghost: Task, due_date: date) -> Task:
        return Task(
            raw_line=ghost.description, description=ghost.description,
            priority=ghost.priority, tags=ghost.tags.copy(),
            due_date=due_date, is_ghost=False
        )

    def _set_initial_recurrence_date(self, ghost: Task):
        ghost.next_recurrence_date = self._calculate_next_occurrence(ghost, from_date=date.today())
        logger.info(f"Set initial recurrence date for '{ghost.description}' to {ghost.next_recurrence_date}")

    def _calculate_next_occurrence(self, ghost: Task, from_date: date) -> date:
        if not ghost.recurrence:
            return from_date + timedelta(days=9999)
        
        rule_parts = [f"{k.upper()}={v}" for k, v in ghost.recurrence.items()]
        rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}\nRRULE:{';'.join(rule_parts)}"
        
        try:
            rule = rrulestr(rule_str, ignoretz=True)
            next_dt = rule.after(datetime.combine(from_date, time(0, 0)))
            return next_dt.date() if next_dt else from_date
        except Exception as e:
            logger.error(f"Could not parse recurrence rule for '{ghost.description}': {e}")
            return from_date

class NumberingProcessor:
    def process(self, tasks: List[Task]):
        logger.info("Assigning numbers to new tasks...")
        used_numbers = {task.number for task in tasks if task.number is not None}
        next_number = 1
        for task in tasks:
            if task.number is None and not task.is_ghost and not task.is_constructor: # Don't number ghosts or constructors
                while next_number in used_numbers:
                    next_number += 1
                task.number = next_number
                used_numbers.add(next_number)

class ProjectProcessor:
    def process(self, tasks: List[Task]):
        logger.info("Applying project blocking statuses...")
        for task in tasks:
            if task.children and any(not child.is_completed for child in task.children):
                if "@@blocked" not in task.virtual_tags: task.virtual_tags.append("@@blocked")
            if task.parent and not task.is_completed and not task.parent.is_constructor:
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
