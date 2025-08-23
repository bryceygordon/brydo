## Current Phase: Phase 7.3 - Automatic Ghost Task Creation

## Recent Commits:
```
- e6b25de chore: (workflow): adopt foolproof manual file update process (75 minutes ago)
- 8649a51 docs: updated roadmap and changelog (2 hours ago)
- d460c5f feat: (postpone): implement full postpone and default value logic (2 hours ago)
- 8df08d7 feat: (parser): correctly convert mid-string tags to text (2 hours ago)
- 09618e8 chore(workflow): adopt && operator for safe, atomic commands (2 hours ago)
```

## Active Files:

### src/otm/processor.py
```python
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

```

### src/otm/core.py
```python
# src/core.py
"""
Core processing logic for the Brydo Task Manager.
"""
import logging
import sys
import shutil
import os
from typing import List, Optional
from otm.config import Config
from otm.lock import acquire_lock, release_lock
from otm.parser import Parser
from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor
from otm.sorter import Sorter
from otm.composer import Composer
from otm.file_manager import FileManager
from otm.task import Task

logger = logging.getLogger(__name__)

def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            original_lines = f.readlines()
    except FileNotFoundError:
        original_lines = []

    start_marker = f"###---{section}---###"
    end_marker = f"###---{section} end---###"
    stripped_lines = [line.strip() for line in original_lines]

    try:
        start_index = stripped_lines.index(start_marker)
        end_index = stripped_lines.index(end_marker)
    except ValueError:
        logger.warning(f"Section '{section}' not found in {filepath}. Appending content.")
        return original_lines + [start_marker + '\n'] + [line + '\n' for line in new_lines] + [end_marker + '\n']

    lines_before = original_lines[:start_index + 1]
    lines_after = original_lines[end_index:]
    
    new_lines_with_nl = [line if line.endswith('\n') else line + '\n' for line in new_lines]

    return lines_before + new_lines_with_nl + lines_after

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:
    config = Config(filepath=todo_filepath)
    parser = Parser()
    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw)
    
    processors = [
        AliasProcessor(config.aliases_config),
        ConstructorProcessor(config.constructors_config),
        RecurrenceProcessor(),
        PostponeProcessor(config.defaults_config),
        NumberingProcessor(),
        ProjectProcessor(),
        StatusProcessor()
    ]
    
    all_tasks = tasks
    for processor in processors:
        if isinstance(processor, RecurrenceProcessor):
            newly_spawned = processor.process(all_tasks)
            all_tasks.extend(newly_spawned)
        else:
            processor.process(all_tasks)

    if tag_filter:
        all_tasks = [task for task in all_tasks if tag_filter in task.tags]
    
    sorter = Sorter()
    return sorter.sort_tasks(all_tasks)

def add_task(todo_filepath: str, description: str):
    try:
        with open(todo_filepath, "r+", encoding="utf-8") as f:
            lines = f.readlines()
            try:
                end_marker = "###---todo end---###"
                stripped_lines = [line.strip() for line in lines]
                end_index = stripped_lines.index(end_marker)
                lines.insert(end_index, f"{description}\n")
            except ValueError:
                logger.error("Could not find '###---todo end---###' marker. Task not added.")
                return
            f.seek(0)
            f.writelines(lines)
            logger.info(f"Added task: '{description}'")
    except FileNotFoundError:
        logger.error(f"File not found: {todo_filepath}")

def complete_task(todo_filepath: str, task_number: int):
    tasks = get_tasks(todo_filepath=todo_filepath)
    task_to_complete = next((task for task in tasks if task.number == task_number), None)
    
    if not task_to_complete:
        logger.warning(f"Task {task_number} not found.")
        return

    task_to_complete.is_completed = True
    
    sorter = Sorter()
    sorted_tasks = sorter.sort_tasks(tasks)
    
    composer = Composer()
    regular_tasks = [task for task in sorted_tasks if not task.is_ghost and not task.is_constructor]
    composed_lines = composer.compose_lines(regular_tasks)

    final_content_lines = _read_and_replace_section(todo_filepath, composed_lines, 'todo')
    
    FileManager.atomic_write_raw(todo_filepath, final_content_lines)
    logger.info(f"Task {task_number} marked as complete.")

def process_tasks(todo_filepath, backup=False):
    if not acquire_lock(): sys.exit(1)
    try:
        if backup:
            backup_path = f"{todo_filepath}.bak"
            shutil.copy2(todo_filepath, backup_path)
            logger.info(f"Created backup at {backup_path}")

        processed_tasks = get_tasks(todo_filepath)
        composer = Composer()

        regular_tasks = [task for task in processed_tasks if not task.is_ghost and not task.is_constructor]
        composed_todo_lines = composer.compose_lines(regular_tasks)
        
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        FileManager.atomic_write_raw(todo_filepath, final_content)

    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
    finally:
        release_lock()

```

### tests/test_ghost_processor.py
```python
"""
Tests for the GhostCreationProcessor.
"""
from datetime import date
from otm.processor import GhostCreationProcessor
from otm.task import Task
import pytest

def test_ghost_processor_moves_recurring_task_to_ghost():
    """
    Tests that a regular task with r: rule is converted to a ghost task.
    """
    task = Task(
        raw_line="Daily standup r:freq=daily",
        description="Daily standup",
        recurrence={"freq": "daily"},
        is_ghost=False
    )
    
    processor = GhostCreationProcessor()
    processor.process([task])
    
    assert task.is_ghost == True
    assert task.recurrence == {"freq": "daily"}

def test_ghost_processor_spawns_if_due_today(mocker):
    """
    Tests that if a ghost task is due today, it spawns immediately.
    """
    today = date(2025, 8, 22)
    mocked_date = mocker.patch('otm.processor.date')
    mocked_date.today.return_value = today
    
    task = Task(
        raw_line="Daily review r:freq=daily",
        description="Daily review",
        recurrence={"freq": "daily"},
        is_ghost=False
    )
    
    processor = GhostCreationProcessor()
    new_tasks = processor.process([task])
    
    # Original task should become a ghost
    assert task.is_ghost == True
    
    # Should spawn one new task for today
    assert len(new_tasks) == 1
    assert new_tasks[0].description == "Daily review"
    assert new_tasks[0].is_ghost == False
    assert new_tasks[0].due_date == today

def test_ghost_processor_ignores_non_recurring_tasks():
    """
    Tests that tasks without recurrence rules are left unchanged.
    """
    task = Task(
        raw_line="Regular task",
        description="Regular task",
        recurrence=None,
        is_ghost=False
    )
    
    processor = GhostCreationProcessor()
    new_tasks = processor.process([task])
    
    assert task.is_ghost == False
    assert len(new_tasks) == 0

def test_ghost_processor_ignores_existing_ghosts():
    """
    Tests that tasks already marked as ghosts are not processed again.
    """
    task = Task(
        raw_line="Existing ghost r:freq=weekly",
        description="Existing ghost",
        recurrence={"freq": "weekly"},
        is_ghost=True
    )
    
    processor = GhostCreationProcessor()
    new_tasks = processor.process([task])
    
    assert task.is_ghost == True
    assert len(new_tasks) == 0

```

## Test Results:
```
============================= test session starts ==============================
platform linux -- Python 3.13.7, pytest-8.4.0, pluggy-1.6.0 -- /home/bryceg/sync/scripts/brydo/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/bryceg/sync/scripts/brydo
configfile: pyproject.toml
plugins: mock-3.14.0
collecting ... collected 23 items / 1 error

==================================== ERRORS ====================================
________________ ERROR collecting tests/test_ghost_processor.py ________________
ImportError while importing test module '/home/bryceg/sync/scripts/brydo/tests/test_ghost_processor.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_ghost_processor.py:5: in <module>
    from otm.processor import GhostCreationProcessor
E   ImportError: cannot import name 'GhostCreationProcessor' from 'otm.processor' (/home/bryceg/sync/scripts/brydo/src/otm/processor.py)
=========================== short test summary info ============================
ERROR tests/test_ghost_processor.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
=============================== 1 error in 0.18s ===============================

```

## Current Roadmap Items:
- [ ] (R.7.3) **Automatic Ghost Task Creation**
- [ ] (R.7.3.1) Implement a `GhostCreationProcessor` to run during `bd process`.
- [ ] (R.7.3.2) The processor will find regular tasks with `r:` rules, remove them from the `todo` section, and create a corresponding ghost task in the `ghosts` section.
- [ ] (R.7.3.3) If the recurrence is due today or in the past, it will immediately spawn the first task instance.
- [ ] (R.7.4) **Project Logic Enhancements**
- [ ] (R.7.4.1) When a parent project is completed, automatically complete all of its uncompleted child tasks.
- [ ] (R.7.4.2) Add a persistent `@@project` virtual tag to any task that has or has ever had children.
- [ ] (R.7.5) **Recursive Project Recurrence**
- [ ] (R.7.5.1) Modify `RecurrenceProcessor` to recursively spawn child tasks for projects.
- [ ] (R.7.5.2) Ensure all spawned subtasks are reset to an uncompleted state while retaining their other original attributes.
- [ ] (R.7.6) **Advanced Display & Tagging**
- [ ] (R.7.6.1) Implement tag inheritance for filtering in the `bd list` command.
- [ ] (R.7.6.2) Add a toggle (`expose_virtual_tags: True`) in `default values` to write virtual tags into `todo.txt` during processing.
- [ ] (R.7.6.3) Colorize individual tag text in `list` output based on `###---tags---###` config.
- [ ] (R.7.6.4) Colorize the entire task description string based on virtual tag hierarchy (`@@no` > `@@blocked` > etc.).
- [ ] (R.7.6.5) Colorize the due date string (`d:YYYY-MM-DD`) based on its status.
- [ ] (R.7.7) **Automatic Archiving**
- [ ] (R.7.7.1) Integrate into the `bd process` command.
- [ ] (R.7.7.2) Move completed (`x ...`) tasks to a default `~/done.txt` file.
- [ ] (R.7.7.3) Add a `@done(YYYY-MM-DD)` tag to tasks upon archiving.
- [ ] (R.7.7.4) Ensure children of completed projects are also archived in the same run.
- [ ] (R.7.8) **Ghost Task Identification**
- [ ] (R.7.8.1) Automatically assign a `@@ghost` virtual tag to all tasks parsed from the `###---ghosts---###` section.
- [ ] (R.7.9) **Segregate '@@no' Tasks**
- [ ] (R.7.9.1) During `bd process`, move tasks with the `@@no` virtual tag out of the main `todo` section.
- [ ] (R.7.9.2) Place them into a new, dedicated `###---no---###` section within `todo.txt`.
