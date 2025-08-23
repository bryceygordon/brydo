#!/usr/bin/env python3
"""
fix_commit.py - Ensure commit.py works with new structure
"""
import os

def check_commit_script():
    """Check if commit.py exists and is functional"""
    
    if not os.path.exists('commit.py'):
        # Create a basic commit.py
        content = '''#!/usr/bin/env python3
"""
Commit script for Brydo project
"""
import subprocess
import sys

def run_tests():
    """Run test suite"""
    print("🧪 Running tests...")
    result = subprocess.run(["pytest", "-x"], capture_output=True, text=True)
    if result.returncode != 0:
        print("❌ Tests failed!")
        print(result.stdout)
        return False
    print("✅ Tests passed!")
    return True

def commit_changes():
    """Create git commit"""
    message = input("Enter commit message: ")
    if not message:
        print("❌ No commit message provided")
        return False
    
    # Stage changes
    subprocess.run(["git", "add", "-A"])
    
    # Commit
    result = subprocess.run(["git", "commit", "-m", message], capture_output=True, text=True)
    if result.returncode != 0:
        print("❌ Commit failed")
        print(result.stderr)
        return False
    
    print("✅ Committed successfully!")
    return True

def main():
    """Main entry point"""
    print("🚀 Brydo Commit Process")
    print("=" * 50)
    
    if not run_tests():
        print("\\nFix tests before committing!")
        sys.exit(1)
    
    if not commit_changes():
        sys.exit(1)
    
    print("\\n✅ All done!")

if __name__ == "__main__":
    main()
'''
        
        with open('commit.py', 'w') as f:
            f.write(content)
        os.chmod('commit.py', 0o755)
        print("✅ Created new commit.py")
    else:
        print("✅ commit.py exists")
        # Make it executable
        os.chmod('commit.py', 0o755)

if __name__ == "__main__":
    check_commit_script()
