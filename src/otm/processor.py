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
    def __init__(self, constructors_config: Dict):
        self.constructors_config = constructors_config or {}

    def process(self, tasks: List[Task]):
        logger.info("Applying constructors...")
        for const_task in [t for t in tasks if t.is_constructor]:
            if const_task.tags or const_task.recurrence:
                logger.debug(f"Processing inline constructor: '{const_task.description}'")
                for child in const_task.children:
                    for tag in const_task.tags:
                        if tag not in child.tags: child.tags.append(tag)
                    if const_task.recurrence and not child.recurrence: child.recurrence = const_task.recurrence.copy()
            
            constructor_name = const_task.description
            if constructor_name in self.constructors_config:
                logger.debug(f"Processing named constructor: '{constructor_name}'")
                definition = self.constructors_config[constructor_name]
                tags_to_apply = [t.strip('@') for t in definition.get('tags', '').split()]
                str_to_prepend = definition.get('str')
                recurrence_to_apply = {'freq': definition.get('freq')} if definition.get('freq') else None

                for child in const_task.children:
                    if str_to_prepend: child.description = f"{str_to_prepend} {child.description}"
                    for tag in tags_to_apply:
                        if tag and tag not in child.tags: child.tags.append(tag)
                    if recurrence_to_apply and not child.recurrence: child.recurrence = recurrence_to_apply.copy()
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
                task.number = num
                used.add(num)
class ProjectProcessor:
    def process(self, tasks: List[Task]):
        for task in tasks:
            if task.children and any(not c.is_completed for c in task.children):
                if "@@blocked" not in task.virtual_tags: task.virtual_tags.append("@@blocked")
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
            if task.description.startswith('w '):
                task.virtual_tags.append("@@waiting")
                task.description = task.description[2:]
            if task.description.startswith('n '):
                task.virtual_tags.append("@@no")
                task.description = task.description[2:]

class PostponeProcessor:
    def __init__(self, defaults_config: Dict):
        self.defaults = defaults_config or {}

    def _parse_duration(self, duration_str: str) -> timedelta:
        if not duration_str or not isinstance(duration_str, str):
            return timedelta(days=0)
        
        match = re.match(r'(\d+)([dDwWmM])', duration_str)
        if not match:
            return timedelta(days=0)

        num = int(match.group(1))
        unit = match.group(2).lower()

        if unit == 'd':
            return timedelta(days=num)
        elif unit == 'w':
            return timedelta(weeks=num)
        elif unit == 'm':
            return timedelta(days=num * 30) # Approximation
        return timedelta(days=0)

    def process(self, tasks: List[Task]):
        logger.info("Postponing tasks...")
        default_duration_str = self.defaults.get('postpone', '0d')
        default_duration = self._parse_duration(default_duration_str)

        for task in tasks:
            if not task.postpone_rule:
                continue

            duration = timedelta(days=0)
            if task.postpone_rule == 'default':
                duration = default_duration
            else:
                duration = self._parse_duration(task.postpone_rule)

            if duration.days > 0:
                base_date = task.due_date or date.today()
                task.due_date = base_date + duration
                logger.debug(f"Postponed '{task.description}' to {task.due_date}")

            # Clear the rule and prefix after applying it
            task.postpone_rule = None
            if task.description.lower().startswith('p '):
                 task.description = task.description[2:].strip()
