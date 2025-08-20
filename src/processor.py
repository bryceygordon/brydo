# src/processor.py
"""
Contains Processors that apply logic and transformations to a list of tasks.
"""
import logging
from typing import List, Dict, Any
from datetime import date, datetime, time
from dateutil.rrule import rrule, rrulestr, DAILY, WEEKLY, MONTHLY, YEARLY
from dateutil.parser import parse as parse_date
from src.task import Task

logger = logging.getLogger(__name__)

class RecurrenceProcessor:
    """
    Handles spawning of new tasks based on advanced recurrence rules.
    """
    def process(self, tasks: List[Task]) -> List[Task]:
        """
        Checks for due recurring tasks, spawns new tasks, and updates ghost tasks.
        """
        logger.info("Processing recurring tasks...")
        newly_spawned_tasks = []
        today = date.today()

        ghost_tasks = [task for task in tasks if task.is_ghost and not task.is_completed]

        for ghost in ghost_tasks:
            if ghost.next_recurrence_date is None:
                # First run for this ghost, calculate its first recurrence date
                self._set_initial_recurrence_date(ghost)
            
            # Check if the task is due to spawn
            if ghost.next_recurrence_date and ghost.next_recurrence_date <= today:
                # Spawn a new task for each due date from the last check until today
                last_due = ghost.next_recurrence_date
                while last_due <= today:
                    new_task = self._spawn_task(ghost, due_date=last_due)
                    newly_spawned_tasks.append(new_task)
                    
                    # Calculate the next occurrence
                    next_due = self._calculate_next_occurrence(ghost, from_date=last_due)
                    if next_due == last_due: # Failsafe for invalid rules
                        logger.error(f"Recurrence rule for '{ghost.description}' is not advancing.")
                        break
                    last_due = next_due
                
                ghost.next_recurrence_date = last_due # Update ghost with the next future date

        return newly_spawned_tasks

    def _spawn_task(self, ghost: Task, due_date: date) -> Task:
        """Creates a new non-ghost task from a ghost template."""
        return Task(
            raw_line=ghost.description,
            description=ghost.description,
            priority=ghost.priority,
            tags=ghost.tags.copy(),
            due_date=due_date,
            is_ghost=False
        )

    def _set_initial_recurrence_date(self, ghost: Task):
        """Calculates the first upcoming recurrence date for a new ghost task."""
        ghost.next_recurrence_date = self._calculate_next_occurrence(ghost, from_date=date.today())
        logger.info(f"Set initial recurrence date for '{ghost.description}' to {ghost.next_recurrence_date}")

    def _calculate_next_occurrence(self, ghost: Task, from_date: date) -> date:
        """Uses dateutil to find the next occurrence based on the rule."""
        if not ghost.recurrence:
            return from_date + timedelta(days=9999) # Effectively disable if no rule
        
        # Convert our rule dict to something rrulestr can understand
        rule_parts = [f"{k.upper()}={v}" for k, v in ghost.recurrence.items()]
        rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}\nRRULE:{';'.join(rule_parts)}"
        
        try:
            rule = rrulestr(rule_str, ignoretz=True)
            next_date = rule.after(datetime.combine(from_date, time(0, 0)))
            return next_date.date() if next_date else from_date
        except Exception as e:
            logger.error(f"Could not parse recurrence rule for '{ghost.description}': {e}")
            return from_date

# ... (NumberingProcessor, ProjectProcessor, StatusProcessor remain the same)
class NumberingProcessor:
    def process(self, tasks: List[Task]):
        logger.info("Assigning numbers to new tasks...")
        used_numbers = {task.number for task in tasks if task.number is not None}
        next_number = 1
        for task in tasks:
            if task.number is None:
                while next_number in used_numbers: next_number += 1
                task.number = next_number
                used_numbers.add(next_number)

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
