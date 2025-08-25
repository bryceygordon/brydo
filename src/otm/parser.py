# src/parser.py
import logging, re
from typing import List, Optional, Dict
from datetime import datetime, date
from otm.task import Task
logger = logging.getLogger(__name__)

import re
from functools import lru_cache

class OptimizedPatterns:
    """Cached regex patterns for improved parsing performance."""
    
    @staticmethod
    @lru_cache(maxsize=32)
    def get_cached_pattern(pattern_str: str, flags=0):
        """Get a cached compiled regex pattern."""
        return re.compile(pattern_str, flags)
    
    @staticmethod
    @lru_cache(maxsize=16)
    def get_tag_pattern():
        """Cached pattern for tag extraction."""
        return OptimizedPatterns.get_tag_pattern()
    
    @staticmethod 
    @lru_cache(maxsize=16)
    def get_date_pattern():
        """Cached pattern for date extraction."""
        return OptimizedPatterns.get_date_pattern()
    
    @staticmethod
    @lru_cache(maxsize=16) 
    def get_priority_pattern():
        """Cached pattern for priority extraction."""
        return OptimizedPatterns.get_priority_pattern()
    
    @staticmethod
    @lru_cache(maxsize=16)
    def get_recurrence_pattern():
        """Cached pattern for recurrence extraction."""
        return re.compile(r'r:([a-zA-Z0-9_-]+)')

class Parser:
    def parse_lines(self, tasks_raw: List[str], ghosts_raw: List[str] = None, no_raw: List[str] = None) -> List[Task]:
        tasks = self._parse_task_list(tasks_raw, is_ghost=False)
        ghosts = self._parse_task_list(ghosts_raw or [], is_ghost=True)
        no_tasks = self._parse_task_list(no_raw or [], is_ghost=False, is_no_section=True)
        all_tasks = tasks + ghosts + no_tasks
        logger.info(f"Parsed {len(tasks)} regular, {len(ghosts)} ghost, and {len(no_tasks)} no tasks.")
        return all_tasks
    def _parse_task_list(self, raw_lines: List[str], is_ghost: bool, is_no_section: bool = False) -> List[Task]:
        tasks, parent_stack = [], []
        for line in raw_lines:
            if not line.strip() or line.strip().startswith('#'): continue
            task = self._parse_line(line, is_ghost=is_ghost)
            while parent_stack and task.indentation_level <= parent_stack[-1].indentation_level:
                parent_stack.pop()
            if parent_stack:
                parent = parent_stack[-1]
                parent.children.append(task); task.parent = parent
            parent_stack.append(task); tasks.append(task)
            # Add @@ghost virtual tag to all ghost section tasks
        if is_ghost:
            for task in tasks:
                if "@@ghost" not in task.virtual_tags:
                    task.virtual_tags.append("@@ghost")
        
        # Add @@no virtual tag to all no section tasks
        if is_no_section:
            for task in tasks:
                if "@@no" not in task.virtual_tags:
                    task.virtual_tags.append("@@no")
                # Also set the is_no_task flag for consistency
                task.is_no_task = True
        
        return tasks
    def _parse_line(self, raw_line: str, is_ghost: bool = False) -> Task:
        line, indent = raw_line.lstrip(' '), len(raw_line) - len(raw_line.lstrip(' '))
        line = line.strip()
        
        # Special handling for list-style items
        original_stripped = line
        if original_stripped.startswith('- '):
            # Ensure list items have at least some indentation if they had none
            if indent == 0:
                indent = 4  # Treat top-level list items as indented
        
        line = re.sub(r'^[-\*\+]\s+', '', line)

        line, is_constructor = (line[2:].strip(), True) if line.startswith('$ ') else (line, False)
        line, is_completed = (line[2:].strip(), True) if line.startswith('x ') else (line, False)
        
        postpone_rule = None
        if line.startswith('p '):
            postpone_rule, line = 'default', line[2:].strip()
        
        num_match = re.match(r'^(\d+)\s', line)
        number = int(num_match.group(1)) if num_match else None
        if num_match: line = line[num_match.end():].strip()
        
        def extract_date(p, t):
            m = re.search(p, t)
            if not m: return None, t
            try: return datetime.strptime(m.group(1), '%Y-%m-%d').date(), t.replace(m.group(0), '')
            except ValueError: return None, t
        
        c, line = extract_date(r'\sc:(\d{4}-\d{2}-\d{2})', line)
        d, line = extract_date(r'\sd:(\d{4}-\d{2}-\d{2})', line)
        s, line = extract_date(r'\ss:(\d{4}-\d{2}-\d{2})', line)
        rd, line = extract_date(r'\srd:(\d{4}-\d{2}-\d{2})', line)
        if not c and not is_ghost: c = date.today()
        
        r_match = re.search(r'\sr:(\S+)', line)
        recurrence = None
        if r_match:
            try: recurrence = dict(i.split("=") for i in r_match.group(1).split(";"))
            except ValueError: recurrence = {"rule": r_match.group(1)}
            line = line.replace(r_match.group(0), '')
            
        # Extract regular tags (single @) and virtual tags (double @@)
        all_tags = re.findall(r'@@?(\S+)', line)
        tags = []
        virtual_tags = []
        
        for tag in all_tags:
            if line.count(f"@@{tag}") > 0:
                # This is a virtual tag (@@)
                virtual_tags.append(f"@@{tag}")
                line = line.replace(f"@@{tag}", "").strip()
            elif line.count(f"@{tag}") > 0:
                # This is a regular tag (@)
                tags.append(tag)
                line = re.sub(f'@{re.escape(tag)}', '', line)
        
        line = re.sub(r'\s+', ' ', line).strip()  # Clean up extra spaces
        
        p_match = re.search(r'\sp:(\d+)', line)
        priority = 0
        if p_match:
            priority = int(p_match.group(1))
            line = line.replace(p_match.group(0), '').strip()
        else:
            bang_match = re.search(r'(\s!+)$', line)
            if bang_match:
                priority = len(bang_match.group(1).replace(" ", ""))
                line = line[:bang_match.start()].strip()

        postpone_match = re.search(r'\sp:(\S+)', line)
        if postpone_match:
            postpone_rule = postpone_match.group(1)
            line = line.replace(postpone_match.group(0), '')
                
        return Task(raw_line=raw_line, description=line.strip(), is_completed=is_completed, indentation_level=indent // 4, number=number, creation_date=c, due_date=d, start_date=s, is_ghost=is_ghost, recurrence=recurrence, next_recurrence_date=rd, tags=tags, virtual_tags=virtual_tags, priority=priority, is_constructor=is_constructor, postpone_rule=postpone_rule)
