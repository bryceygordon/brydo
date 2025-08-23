#!/usr/bin/env python3
"""
fix_ai_sync.py - Fix the syntax error in ai_sync.py
"""
import os

def fix_ai_sync():
    """Fix the string literal error in ai_sync.py"""
    
    with open('ai_sync.py', 'r') as f:
        content = f.read()
    
    # Fix the rollback script string literal issue
    content = content.replace(
        '''rollback_content = """#!/usr/bin/env python3
"""
Rollback script - restores files to their previous state
"""''',
        '''rollback_content = """#!/usr/bin/env python3
\"\"\"
Rollback script - restores files to their previous state
\"\"\"'''
    )
    
    with open('ai_sync.py', 'w') as f:
        f.write(content)
    
    print("✅ Fixed ai_sync.py syntax error")

if __name__ == "__main__":
    fix_ai_sync()
    
    # Test that it works
    import subprocess
    result = subprocess.run(["python", "ai_sync.py", "--help"], capture_output=True)
    if result.returncode == 0:
        print("✅ ai_sync.py is now working")
    else:
        print("❌ Still has issues:", result.stderr.decode())
