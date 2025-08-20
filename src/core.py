# src/core.py
"""
Core processing logic for the Brydo Task Manager.
"""
import logging
import sys
from typing import List, Optional
from src.config import Config
from src.lock import acquire_lock, release_lock
from src.parser import Parser
from src.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager

logger = logging.getLogger(__name__)

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:
    config = Config(filepath=todo_filepath)
    parser = Parser()
    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw)

    # --- Run Processors ---
    # Aliases and constructors should run early
    alias_processor = AliasProcessor(config.aliases_config)
    alias_processor.process(tasks)

    constructor_processor = ConstructorProcessor()
    constructor_processor.process(tasks)

    recurrence_processor = RecurrenceProcessor()
    newly_spawned_tasks = recurrence_processor.process(tasks)
    
    all_tasks = tasks + newly_spawned_tasks

    numbering_processor = NumberingProcessor()
    numbering_processor.process(all_tasks)

    project_processor = ProjectProcessor()
    project_processor.process(all_tasks)
    
    status_processor = StatusProcessor()
    status_processor.process(all_tasks)

    if tag_filter:
        all_tasks = [task for task in all_tasks if tag_filter in task.tags]

    sorter = Sorter()
    return sorter.sort_tasks(all_tasks)

# ... (rest of the file remains the same)
def add_task(todo_filepath: str, description: str):
    # ...
    pass

def complete_task(todo_filepath: str, task_number: int):
    # ...
    pass

def process_tasks(todo_filepath='todo.txt'):
    if not acquire_lock(): sys.exit(1)
    try:
        tasks_to_process = get_tasks(todo_filepath)
        composer = Composer()
        composed_lines = composer.compose_lines(tasks_to_process)
        FileManager.atomic_write(todo_filepath, composed_lines)
    # ... (exception handling)
    finally:
        release_lock()
