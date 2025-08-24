#!/usr/bin/env python3
"""
Fix core.py integration issues:
1. Fix undefined archive_path in get_tasks function
2. Ensure proper processor integration
"""
import os

def fix_core_archive_path_issue():
    """Fix the undefined archive_path variable in core.py"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # The issue is that get_tasks doesn't have archive_path parameter but the code references it
    # We need to fix this by either removing the ArchiveProcessor from get_tasks or handling it properly
    
    # Fix 1: Remove ArchiveProcessor from get_tasks since it's only for processing, not reading
    if 'def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:' in content:
        # Find the archive_path_to_use line and remove the ArchiveProcessor from get_tasks
        old_section = '''    # Feature 7.3: Add ArchiveProcessor with configurable path
    archive_path_to_use = archive_path or config.defaults_config.get("archive_path", "~/done.txt")
    processors.append(ArchiveProcessor(archive_path=archive_path_to_use))
    processors.append(NoTaskProcessor())'''
        
        new_section = '''    # Feature 7.3: Add NoTaskProcessor (ArchiveProcessor only used in process_tasks)
    processors.append(NoTaskProcessor())'''
        
        content = content.replace(old_section, new_section)
    
    with open(core_file, 'w') as f:
        f.write(content)
    
    print("✅ Fixed archive_path issue in core.py")

def main():
    """Fix the core integration issues"""
    print("🔧 Fixing core.py integration issues...")
    
    fix_core_archive_path_issue()
    print("🎉 Core functions fixed!")

if __name__ == "__main__":
    main()
    
    # Test the ghost virtual tags now
    print("\n🧪 Testing @@ghost virtual tags again...")
    os.system("pytest tests/test_segregation_archiving.py::TestGhostVirtualTags::test_ghost_section_tasks_get_ghost_tag -xvs")
