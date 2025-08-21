# src/parser.py
"""
Contains the Parser class for converting raw text lines into Task objects.
"""
import logging
import re
from typing import List, Optional, Dict
from datetime import datetime, date
from src.task import Task

logger = logging.getLogger(__name__)

class Parser:
    """
    Parses a list of raw strings from todo.txt into a list of Task objects.
    """
    def parse_lines(self, tasks_raw: List[str], ghosts_raw: List[str] = None) -> List[Task]:
        """
        Parses both regular tasks and ghost tasks from their raw lines.
        """
        if ghosts_raw is None:
            ghosts_raw = []
            
        tasks = self._parse_task_list(tasks_raw, is_ghost=False)
        ghosts = self._parse_task_list(ghosts_raw, is_ghost=True)
        
        all_tasks = tasks + ghosts
        
        logger.info(f"Parsed {len(tasks)} regular and {len(ghosts)} ghost tasks.")
        return all_tasks

    def _parse_task_list(self, raw_lines: List[str], is_ghost: bool) -> List[Task]:
        tasks = []
        parent_stack = []
        for line in raw_lines:
            if not line.strip() or line.strip().startswith('#'): continue
            
            task = self._parse_line(line, is_ghost=is_ghost)
            
            while parent_stack and task.indentation_level <= parent_stack[-1].indentation_level:
                parent_stack.pop()
            
            if parent_stack:
                parent = parent_stack[-1]
                parent.children.append(task)
                task.parent = parent
            
            parent_stack.append(task)
            tasks.append(task)
        return tasks

    def _parse_line(self, raw_line: str, is_ghost: bool = False) -> Task:
        """
        Parses a single line into a Task object.
        """
        line = raw_line
        leading_spaces = len(line) - len(line.lstrip(' '))
        indentation_level = leading_spaces // 4
        line = line.strip()

        is_constructor = False
        if line.startswith('$ '):
            is_constructor = True
            line = line[2:].strip()

        is_completed = False
        if line.startswith('x '):
            is_completed = True
            line = line[2:].strip()

        number: Optional[int] = None
        num_match = re.match(r'^(\d+)\s', line)
        if num_match:
            number = int(num_match.group(1))
            line = line[num_match.end():].strip()

        def extract_date(pattern: str, text: str):
            match = re.search(pattern, text)
            if not match: return None, text
            try:
                dt = datetime.strptime(match.group(1), '%Y-%m-%d').date()
                text = text.replace(match.group(0), '')
                return dt, text
            except ValueError:
                logger.warning(f"Invalid date format found: '{raw_line}'")
                return None, text

        creation_date, line = extract_date(r'\sc:(\d{4}-\d{2}-\d{2})', line)
        due_date, line = extract_date(r'\sd:(\d{4}-\d{2}-\d{2})', line)
        start_date, line = extract_date(r'\ss:(\d{4}-\d{2}-\d{2})', line)
        next_recurrence_date, line = extract_date(r'\srd:(\d{4}-\d{2}-\d{2})', line)

        if creation_date is None and not is_ghost:
            creation_date = date.today()

        recurrence = None
        recurrence_match = re.search(r'\sr:(\S+)', line)
        if recurrence_match:
            rule_str = recurrence_match.group(1)
            line = line.replace(recurrence_match.group(0), '')
            try:
                recurrence = dict(item.split("=") for item in rule_str.split(";"))
            except ValueError:
                recurrence = {"rule": rule_str} # Handle simple rules like r:daily
                
        tags = re.findall(r'@(\S+)', line)
        line = re.sub(r'\s*@\S+', '', line).strip()

        priority = 0
        priority_match = re.search(r'\sp:(\d+)', line)
        if priority_match:
            priority = int(priority_match.group(1))
            line = line.replace(priority_match.group(0), '')
        else:
            priority_bangs = re.search(r'(\s!+)$', line)
            if priority_bangs:
                priority = len(priority_bangs.group(1).replace(" ", ""))
                line = line[:priority_bangs.start()]
        
        description = line.strip()

        return Task(
            raw_line=raw_line, description=description,
            is_completed=is_completed, indentation_level=indentation_level,
            number=number, creation_date=creation_date,
            due_date=due_date, start_date=start_date,
            is_ghost=is_ghost, recurrence=recurrence,
            next_recurrence_date=next_recurrence_date,
            tags=tags, priority=priority,
            is_constructor=is_constructor
        )
