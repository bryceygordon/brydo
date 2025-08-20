# src/parser.py
"""
Contains the Parser class for converting raw text lines into Task objects.
"""
import logging
import re
from typing import List, Optional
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

        # 3. Task Number (at the start of the line)
        number: Optional[int] = None
        num_match = re.match(r'^(\d+)\s', line)
        if num_match:
            number = int(num_match.group(1))
            line = line[num_match.end():].strip()

        # 4. Tags (@word)
        tags = re.findall(r'@(\S+)', line)
        # Remove tags from the line to not interfere with other parsers
        line = re.sub(r'\s*@\S+', '', line).strip()

        # 5. Priorities (! and p: format)
        priority = 0
        # Handle p:XX format
        priority_match = re.search(r'\sp:(\d+)', line)
        if priority_match:
            priority = int(priority_match.group(1))
            line = line[:priority_match.start()] + line[priority_match.end():]
            line = line.strip()
        else:
            # Handle trailing '!' format
            priority_bangs = re.search(r'(\s!+)$', line)
            if priority_bangs:
                priority = len(priority_bangs.group(1).replace(" ", ""))
                line = line[:priority_bangs.start()].strip()

        description = line

        return Task(
            raw_line=raw_line,
            description=description,
            is_completed=is_completed,
            indentation_level=indentation_level,
            number=number,
            tags=tags,
            priority=priority,
        )

