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
from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor, CascadeCompletionProcessor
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
        GhostCreationProcessor(),  # Convert recurring tasks to ghosts,
        RecurrenceProcessor(),
        PostponeProcessor(config.defaults_config),
        NumberingProcessor(),
        ProjectProcessor(),
                CascadeCompletionProcessor(),  # Feature 7.2: Cascade completion,
        StatusProcessor(),
    ]
    
    all_tasks = tasks
    for processor in processors:
        if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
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

        # Separate regular tasks and ghost tasks
        regular_tasks = [task for task in processed_tasks 
                        if not task.is_ghost and not task.is_constructor]
        ghost_tasks = [task for task in processed_tasks 
                      if task.is_ghost and not task.is_constructor]
        composed_todo_lines = composer.compose_lines(regular_tasks)
        
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        FileManager.atomic_write_raw(todo_filepath, final_content)
        # Also update ghosts section
        final_content = _read_and_replace_section(todo_filepath, composed_ghost_lines, 'ghosts')
        FileManager.atomic_write_raw(todo_filepath, final_content)

    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
        # Separate different types of tasks
        regular_tasks = [task for task in processed_tasks 
                        if not task.is_ghost and not task.is_constructor]
        ghost_tasks = [task for task in processed_tasks 
                      if task.is_ghost and not task.is_constructor]
        constructor_tasks = [task for task in processed_tasks 
                           if task.is_constructor]
        
        # Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        
        # Update both sections
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        final_content = _read_and_replace_section(todo_filepath, composed_ghost_lines, 'ghosts')
        
        FileManager.atomic_write_raw(todo_filepath, final_content)

    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
    finally:
        release_lock()
