# src/processor.py
import logging, re
from typing import List, Dict
from datetime import date, datetime, time, timedelta
from dateutil.rrule import rrulestr
from otm.task import Task
logger = logging.getLogger(__name__)
class AliasProcessor:
    def __init__(self, aliases: Dict):
        self.aliases = aliases.get('aliases', []) if aliases else []
        self.alias_map = {k: v for d in self.aliases for k, v in d.items()} if self.aliases else {}
    def process(self, tasks: List[Task]):
        if not self.alias_map: return
        for task in tasks:
            if task.recurrence and isinstance(task.recurrence, dict) and task.recurrence.get("rule") in self.alias_map:
                key, exp = task.recurrence.get("rule"), self.alias_map[task.recurrence.get("rule")]
                try: task.recurrence = dict(i.split("=") for i in exp.split(";"))
                except ValueError: logger.warning(f"Invalid alias expansion: '{exp}'")
class ConstructorProcessor:
    def process(self, tasks: List[Task]):
        for const in [t for t in tasks if t.is_constructor]:
            for child in const.children:
                for tag in const.tags:
                    if tag not in child.tags: child.tags.append(tag)
                if const.recurrence and not child.recurrence:
                    child.recurrence = const.recurrence.copy()
class RecurrenceProcessor:
    def process(self, tasks: List[Task]) -> List[Task]:
        new_tasks, today = [], date.today()
        for ghost in [t for t in tasks if t.is_ghost and not t.is_completed]:
            if not ghost.next_recurrence_date: self._set_initial_date(ghost)
            if ghost.next_recurrence_date and ghost.next_recurrence_date <= today:
                last_due = ghost.next_recurrence_date
                while last_due <= today:
                    new_tasks.append(self._spawn(ghost, due_date=last_due))
                    next_due = self._calc_next(ghost, from_date=last_due)
                    if next_due == last_due: break
                    last_due = next_due
                ghost.next_recurrence_date = last_due
        return new_tasks
    def _spawn(self, ghost: Task, due_date: date) -> Task:
        return Task(raw_line=ghost.description, description=ghost.description, priority=ghost.priority, tags=ghost.tags.copy(), due_date=due_date, is_ghost=False)
    def _set_initial_date(self, ghost: Task):
        ghost.next_recurrence_date = self._calc_next(ghost, from_date=date.today())
    def _calc_next(self, ghost: Task, from_date: date) -> date:
        if not ghost.recurrence: return from_date + timedelta(days=9999)
        rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}\nRRULE:{';'.join([f'{k.upper()}={v}' for k, v in ghost.recurrence.items()])}"
        try:
            next_dt = rrulestr(rule_str, ignoretz=True).after(datetime.combine(from_date, time(0, 0)))
            return next_dt.date() if next_dt else from_date
        except Exception: return from_date
class NumberingProcessor:
    def process(self, tasks: List[Task]):
        used, num = {t.number for t in tasks if t.number}, 1
        for task in tasks:
            if not task.number and not task.is_ghost and not task.is_constructor:
                while num in used: num += 1
                # --- CORRECTED LINES ---
                task.number = num
                used.add(num)
class ProjectProcessor:
    def process(self, tasks: List[Task]):
        for task in tasks:
            # A project is blocked if it has any uncompleted children
            if task.children and any(not c.is_completed for c in task.children):
                if "@@blocked" not in task.virtual_tags: task.virtual_tags.append("@@blocked")
            # A task is blocking if it's an uncompleted child of a parent (that isn't a constructor)
            if task.parent and not task.is_completed and not task.parent.is_constructor:
                if "@@blocking" not in task.virtual_tags: task.virtual_tags.append("@@blocking")
class StatusProcessor:
    def process(self, tasks: List[Task]):
        today = date.today()
        for task in tasks:
            if task.due_date:
                if task.due_date < today: task.virtual_tags.append("@@overdue")
                elif task.due_date == today: task.virtual_tags.append("@@due")
                else: task.virtual_tags.append("@@upcoming")
            if task.start_date and task.start_date > today: task.virtual_tags.append("@@notyet")
            # Remove prefix from description and add virtual tag
            if task.description.startswith('w '):
                task.virtual_tags.append("@@waiting")
                task.description = task.description[2:]
            if task.description.startswith('n '):
                task.virtual_tags.append("@@no")
                task.description = task.description[2:]
