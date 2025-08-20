# src/parser.py
"""
Contains the Parser class for converting raw text lines into Task objects.
"""
import logging
import re
from typing import List, Optional
from datetime import datetime, date
from src.task import Task

logger = logging.getLogger(__name__)

class Parser:
    """
    Parses a list of raw strings from todo.txt into a list of Task objects,
    including establishing parent-child relationships for projects.
    """
    def parse_lines(self, raw_lines: List[str]) -> List[Task]:
        """
        Converts raw text lines into structured Task objects.
        """
        tasks = []
        parent_stack = [] # A stack to keep track of the current parent at each indent level

        for line in raw_lines:
            if not line.strip() or line.strip().startswith('#'):
                continue
            
            task = self._parse_line(line)

            # Determine parent-child relationships based on indentation
            while parent_stack and task.indentation_level <= parent_stack[-1].indentation_level:
                parent_stack.pop()
            
            if parent_stack:
                parent = parent_stack[-1]
                parent.children.append(task)
                task.parent = parent
            
            parent_stack.append(task)
            tasks.append(task)
            
        logger.info(f"Parsed {len(tasks)} tasks and established project hierarchies.")
        return tasks

    def _parse_line(self, raw_line: str) -> Task:
        """
        Parses a single line into a Task object.
        """
        line = raw_line
        # ... (Rest of the parsing logic remains the same)
        leading_spaces = len(line) - len(line.lstrip(' '))
        indentation_level = leading_spaces // 4
        line = line.strip()

        is_completed = False
        if line.startswith('x '):
            is_completed = True
            line = line[2:].strip()

        number: Optional[int] = None
        num_match = re.match(r'^(\d+)\s', line)
        if num_match:
            number = int(num_match.group(1))
            line = line[num_match.end():].strip()

        def extract_date(pattern: str, text: str) -> (Optional[date], str):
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

        if creation_date is None:
            creation_date = date.today()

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
            tags=tags, priority=priority
        )
