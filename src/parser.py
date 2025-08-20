# src/parser.py
"""
Contains the Parser class for converting raw text lines into Task objects.
"""
import logging
from typing import List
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

            raw_line = line
            
            # --- Basic Parsing Logic ---
            
            # 1. Indentation
            leading_spaces = len(line) - len(line.lstrip(' '))
            indentation_level = leading_spaces // 4 # Assuming 4-space indents
            
            line = line.strip()

            # 2. Completion Status
            is_completed = False
            if line.startswith('x '):
                is_completed = True
                line = line[2:]

            description = line

            tasks.append(
                Task(
                    raw_line=raw_line,
                    description=description,
                    is_completed=is_completed,
                    indentation_level=indentation_level,
                )
            )
        
        logger.info(f"Parsed {len(tasks)} tasks.")
        return tasks

