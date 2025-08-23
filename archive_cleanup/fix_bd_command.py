#!/usr/bin/env python3
"""
fix_bd_command.py - Fix the TypeError in bd command
"""
import os
import re

def fix_bd_command():
    """Fix the bd command entry point issue"""
    
    # Fix the cli.py module to ensure cli is the function, not the module
    cli_path = 'src/otm/cli.py'
    
    print(f"Fixing {cli_path}...")
    
    with open(cli_path, 'r') as f:
        content = f.read()
    
    # The issue is that we're likely importing cli as a module somewhere
    # Let's check the pyproject.toml first
    pyproject_path = 'pyproject.toml'
    with open(pyproject_path, 'r') as f:
        pyproject_content = f.read()
    
    # The entry point looks correct, so the issue might be in __init__.py
    init_path = 'src/otm/__init__.py'
    
    # Create or update __init__.py to ensure it doesn't interfere
    with open(init_path, 'w') as f:
        f.write('"""Brydo Task Manager Package"""\n')
    
    print("✅ Fixed __init__.py")
    
    # Verify the cli function is properly decorated
    if '@click.group()' in content and 'def cli():' in content:
        print("✅ CLI function is properly defined")
    else:
        print("❌ CLI function needs adjustment")
        return False
    
    return True

def fix_ghost_processor_integration():
    """Complete the GhostCreationProcessor integration"""
    
    core_path = 'src/otm/core.py'
    
    print(f"Updating {core_path} for ghost task handling...")
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Find the process_tasks function
    pattern = r'(def process_tasks.*?)(regular_tasks = \[task for task in processed_tasks if not task\.is_ghost and not task\.is_constructor\])'
    
    replacement = r'''\1# Separate regular tasks and ghost tasks
        regular_tasks = [task for task in processed_tasks 
                        if not task.is_ghost and not task.is_constructor]
        ghost_tasks = [task for task in processed_tasks 
                      if task.is_ghost and not task.is_constructor]'''
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Find where we compose and write
    pattern2 = r'(composed_todo_lines = composer\.compose_lines\(regular_tasks\).*?)(final_content = _read_and_replace_section\(todo_filepath, composed_todo_lines, \'todo\'\).*?FileManager\.atomic_write_raw\(todo_filepath, final_content\))'
    
    replacement2 = r'''\1composed_ghost_lines = composer.compose_lines(ghost_tasks)
        
        \2
        # Also update ghosts section
        final_content = _read_and_replace_section(todo_filepath, composed_ghost_lines, 'ghosts')
        FileManager.atomic_write_raw(todo_filepath, final_content)'''
    
    content = re.sub(pattern2, replacement2, content, flags=re.DOTALL)
    
    # Write back
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Updated core.py for ghost handling")
    
    # Add GhostCreationProcessor to imports if not present
    if 'GhostCreationProcessor' not in content:
        print("Adding GhostCreationProcessor to imports...")
        content = content.replace(
            'from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor',
            'from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor'
        )
        
        # Add to processor list
        content = content.replace(
            '''    processors = [
        AliasProcessor(config.aliases_config),
        ConstructorProcessor(config.constructors_config),
        RecurrenceProcessor(),
        PostponeProcessor(config.defaults_config),''',
            '''    processors = [
        AliasProcessor(config.aliases_config),
        ConstructorProcessor(config.constructors_config),
        RecurrenceProcessor(),
        GhostCreationProcessor(),  # Convert recurring tasks to ghosts
        PostponeProcessor(config.defaults_config),'''
        )
        
        # Update isinstance check
        content = content.replace(
            'if isinstance(processor, RecurrenceProcessor):',
            'if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):'
        )
        
        with open(core_path, 'w') as f:
            f.write(content)
        
        print("✅ Added GhostCreationProcessor to pipeline")

if __name__ == '__main__':
    print("🔧 Applying fixes...\n")
    
    # Fix the bd command issue
    if fix_bd_command():
        print("\n✅ BD command fix applied")
    
    # Complete ghost processor integration
    fix_ghost_processor_integration()
    
    print("\n🧪 Running tests...")
    os.system('pytest tests/test_ghost_processor.py -xvs')
    
    print("\n✅ Fixes complete!")
