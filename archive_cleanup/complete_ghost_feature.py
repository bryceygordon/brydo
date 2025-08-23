#!/usr/bin/env python3
"""
complete_ghost_feature.py - Complete implementation of Ghost Task Management
Feature Unit 7.1 - This script fixes all issues and completes the implementation
"""
import os
import re
import shutil
from datetime import datetime

def backup_file(filepath):
    """Create a backup of a file before modifying it"""
    backup_path = f"{filepath}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(filepath, backup_path)
    print(f"📦 Backed up {filepath} to {backup_path}")
    return backup_path

def add_ghost_processor_class():
    """Add complete GhostCreationProcessor to processor.py"""
    
    processor_file = 'src/otm/processor.py'
    backup_file(processor_file)
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # First ensure imports are correct
    if 'from dateutil.rrule import rrulestr' not in content:
        content = content.replace(
            'import logging, re',
            'import logging, re\nfrom dateutil.rrule import rrulestr'
        )
    
    # Remove any existing broken GhostCreationProcessor
    if 'class GhostCreationProcessor' in content:
        pattern = r'class GhostCreationProcessor.*?(?=^class |\Z)'
        content = re.sub(pattern, '', content, flags=re.MULTILINE | re.DOTALL)
    
    # Add the complete, working class
    ghost_processor_code = '''
class GhostCreationProcessor:
    """
    Converts regular tasks with recurrence rules into ghost tasks.
    Spawns immediate instances if due today or in the past.
    """
    
    def process(self, tasks: List[Task]) -> List[Task]:
        """Process tasks to convert recurring ones to ghosts and spawn if due."""
        logger.info("Processing ghost task creation...")
        new_tasks = []
        today = date.today()
        
        for task in tasks:
            # Skip if already ghost, constructor, or no recurrence
            if task.is_ghost or task.is_constructor or not task.recurrence:
                continue
            
            # Skip children of constructors
            if task.parent and task.parent.is_constructor:
                continue
            
            # Convert to ghost
            logger.debug(f"Converting to ghost: {task.description}")
            task.is_ghost = True
            
            # Set initial recurrence date if not set
            if not task.next_recurrence_date:
                task.next_recurrence_date = self._calc_next_date(task, today)
            
            # Spawn if due
            if task.next_recurrence_date and task.next_recurrence_date <= today:
                spawned = self._spawn_instance(task, task.next_recurrence_date)
                new_tasks.append(spawned)
                
                # Update next recurrence
                task.next_recurrence_date = self._calc_next_date(
                    task, task.next_recurrence_date + timedelta(days=1)
                )
        
        return new_tasks
    
    def _calc_next_date(self, task: Task, from_date: date) -> date:
        """Calculate next recurrence date."""
        if not task.recurrence:
            return from_date
        
        # Build rrule string
        freq = task.recurrence.get('freq', 'daily').upper()
        rule_parts = [f"FREQ={freq}"]
        
        for key, val in task.recurrence.items():
            if key != 'freq':
                rule_parts.append(f"{key.upper()}={val}")
        
        rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}\\nRRULE:{';'.join(rule_parts)}"
        
        try:
            from dateutil.rrule import rrulestr
            from datetime import datetime, time
            rrule = rrulestr(rule_str, ignoretz=True)
            next_dt = rrule.after(datetime.combine(from_date - timedelta(days=1), time(0, 0)))
            return next_dt.date() if next_dt else from_date
        except Exception as e:
            logger.warning(f"Error calculating recurrence: {e}")
            return from_date
    
    def _spawn_instance(self, ghost: Task, spawn_date: date) -> Task:
        """Spawn a task instance from a ghost."""
        return Task(
            raw_line=ghost.raw_line,
            description=ghost.description,
            priority=ghost.priority,
            tags=ghost.tags.copy() if ghost.tags else [],
            due_date=spawn_date,
            creation_date=date.today(),
            is_ghost=False
        )
'''
    
    # Add the class to the file
    content = content.rstrip() + '\n' + ghost_processor_code
    
    with open(processor_file, 'w') as f:
        f.write(content)
    
    print(f"✅ Added GhostCreationProcessor to {processor_file}")

def update_core_processing():
    """Update core.py to properly handle ghost tasks"""
    
    core_file = 'src/otm/core.py'
    backup_file(core_file)
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Add GhostCreationProcessor to imports if not present
    if 'GhostCreationProcessor' not in content:
        content = content.replace(
            'from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor',
            'from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor'
        )
    
    # Find get_tasks function and add GhostCreationProcessor to pipeline
    if 'GhostCreationProcessor()' not in content:
        pattern = r'(processors = \[.*?)(PostponeProcessor\(config\.defaults_config\),)'
        replacement = r'\1\2\n        GhostCreationProcessor(),'
        content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Update the processor check for new tasks
    content = content.replace(
        'if isinstance(processor, RecurrenceProcessor):',
        'if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):'
    )
    
    with open(core_file, 'w') as f:
        f.write(content)
    
    print(f"✅ Updated {core_file} with ghost processing")

def main():
    """Main execution"""
    print("🔧 Completing Ghost Task Management Feature")
    print("=" * 50)
    
    # Apply all fixes
    add_ghost_processor_class()
    update_core_processing()
    
    print("\n" + "=" * 50)
    print("✅ Ghost Management Feature Complete!")
    
    # Run tests
    print("\n🧪 Running tests...")
    os.system("pytest tests/test_ghost_processor.py -xvs --tb=short")

if __name__ == "__main__":
    main()
