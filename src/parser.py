# src/parser.py
"""
Contains the Parser class for converting raw text lines into Task objects.
"""
import logging
import re
from typing import List, Optional
from datetime import datetime
from src.task import Task

logger = logging.getLogger(__name__)

class Parser:
    """
    Parses a list of raw strings from todo.txt into a list of Task objects.
    """
    def parse_lines(self, raw_lines: List[str]) -> List[Task]:
        """
        Converts raw text lines into structured Task objects.

        Args:
            raw_lines (List[str]): A list of strings from the todo section.

        Returns:
            List[Task]: A list of parsed Task objects.
        """
        tasks = []
        for line in raw_lines:
            if not line.strip() or line.strip().startswith('#'):
                continue # Skip empty or comment lines

            task = self._parse_line(line)
            tasks.append(task)
        
        logger.info(f"Parsed {len(tasks)} tasks.")
        return tasks

    def _parse_line(self, raw_line: str) -> Task:
        """
        Parses a single line into a Task object.

        Args:
            raw_line (str): The raw string for a single task.

        Returns:
            Task: The parsed Task object.
        """
        line = raw_line

        # 1. Indentation
        leading_spaces = len(line) - len(line.lstrip(' '))
        indentation_level = leading_spaces // 4 # Assuming 4-space indents
        line = line.strip()

        # 2. Completion Status
        is_completed = False
        if line.startswith('x '):
            is_completed = True
            line = line[2:].strip()

        # 3. Task Number
        number: Optional[int] = None
        num_match = re.match(r'^(\d+)\s', line)
        if num_match:
            number = int(num_match.group(1))
            line = line[num_match.end():].strip()
        
        # 4. Dates (due: and start:)
        due_date_match = re.search(r'\sd:(\d{4}-\d{2}-\d{2})', line)
        due_date = None
        if due_date_match:
            try:
                due_date = datetime.strptime(due_date_match.group(1), '%Y-%m-%d').date()
                line = line.replace(due_date_match.group(0), '')
            except ValueError:
                logger.warning(f"Invalid due date format found in line: '{raw_line}'")

        start_date_match = re.search(r'\ss:(\d{4}-\d{2}-\d{2})', line)
        start_date = None
        if start_date_match:
            try:
                start_date = datetime.strptime(start_date_match.group(1), '%Y-%m-%d').date()
                line = line.replace(start_date_match.group(0), '')
            except ValueError:
                logger.warning(f"Invalid start date format found in line: '{raw_line}'")

        # 5. Tags (@word)
        tags = re.findall(r'@(\S+)', line)
        line = re.sub(r'\s*@\S+', '', line).strip()

        # 6. Priorities (! and p: format)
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
            raw_line=raw_line,
            description=description,
            is_completed=is_completed,
            indentation_level=indentation_level,
            number=number,
            due_date=due_date,
            start_date=start_date,
            tags=tags,
            priority=priority,
        )

