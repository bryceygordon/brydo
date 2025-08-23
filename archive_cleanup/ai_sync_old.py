#!/usr/bin/env python3
"""
AI Collaboration Sync Tool
Optimizes the workflow between human and AI development.
"""
import subprocess
import sys
import os
import re
import yaml
from datetime import datetime
from pathlib import Path
import argparse
import tempfile

# Configuration
WORKING_SET_FILE = "WORKING_SET.md"
AI_CONTEXT_FILE = "AI_CONTEXT.md"
SESSION_LOG_FILE = "AI_SESSIONS.log"

class AISync:
    def __init__(self):
        self.working_set = self.load_working_set()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
    def load_working_set(self):
        """Load the current working set configuration."""
        if not os.path.exists(WORKING_SET_FILE):
            return {
                'phase': 'Unknown',
                'active_files': [],
                'focus': 'General development',
                'next_steps': []
            }
        
        # Parse markdown file for working set
        with open(WORKING_SET_FILE, 'r') as f:
            content = f.read()
            
        working_set = {}
        # Extract phase from markdown
        phase_match = re.search(r'## Current Focus: (.+)', content)
        if phase_match:
            working_set['phase'] = phase_match.group(1)
            
        # Extract active files
        if '### Active Files:' in content:
            files_section = content.split('### Active Files:')[1].split('###')[0]
            active_files = re.findall(r'- (.+?)(?:\s*\(.+?\))?$', files_section, re.MULTILINE)
            working_set['active_files'] = [f.strip() for f in active_files]
            
        return working_set
    
    def generate_context(self, include_tests=False, include_full_files=False):
        """Generate minimal context for AI."""
        context = []
        
        # 1. Current working phase
        context.append(f"## Current Phase: {self.working_set.get('phase', 'Unknown')}\n")
        
        # 2. Recent git commits (last 5)
        git_log = subprocess.run(
            ["git", "log", "-n", "5", '--pretty=format:- %h %s (%cr)'],
            capture_output=True, text=True
        ).stdout.strip()
        context.append("## Recent Commits:\n```\n" + git_log + "\n```\n")
        
        # 3. Active files content or structure
        context.append("## Active Files:\n")
        for filepath in self.working_set.get('active_files', []):
            if os.path.exists(filepath):
                if include_full_files:
                    with open(filepath, 'r') as f:
                        content = f.read()
                    context.append(f"### {filepath}\n```python\n{content}\n```\n")
                else:
                    # Just show structure (classes and functions)
                    structure = self.extract_structure(filepath)
                    context.append(f"### {filepath} (structure only)\n```\n{structure}\n```\n")
        
        # 4. Test results if requested
        if include_tests:
            test_output = subprocess.run(
                ["pytest", "-v", "--tb=short"],
                capture_output=True, text=True
            ).stdout
            context.append(f"## Test Results:\n```\n{test_output}\n```\n")
        
        # 5. Roadmap section (current items only)
        if os.path.exists("PROJECT_STATE.md"):
            with open("PROJECT_STATE.md", 'r') as f:
                content = f.read()
            # Extract current phase from roadmap
            current_phase_match = re.search(r'## Phase 7[^\n]*\n(.*?)(?=## Phase|\Z)', content, re.DOTALL)
            if current_phase_match:
                phase_content = current_phase_match.group(1)
                # Only show uncompleted items
                uncompleted = re.findall(r'- \[ \] .+', phase_content)
                if uncompleted:
                    context.append("## Current Roadmap Items:\n" + '\n'.join(uncompleted) + '\n')
        
        return '\n'.join(context)
    
    def extract_structure(self, filepath):
        """Extract class and function definitions from a Python file."""
        if not filepath.endswith('.py'):
            return "# Non-Python file"
            
        with open(filepath, 'r') as f:
            lines = f.readlines()
            
        structure = []
        for i, line in enumerate(lines):
            if line.strip().startswith(('def ', 'class ', 'async def ')):
                # Get the definition and its docstring if present
                structure.append(line.rstrip())
                if i + 1 < len(lines) and '"""' in lines[i + 1]:
                    structure.append(lines[i + 1].rstrip())
                    # Find end of docstring
                    for j in range(i + 2, min(i + 10, len(lines))):
                        structure.append(lines[j].rstrip())
                        if '"""' in lines[j]:
                            break
        
        return '\n'.join(structure) if structure else "# Empty or no functions/classes found"
    
    def apply_patch(self, patch_content):
        """Apply a patch file."""
        result = subprocess.run(
            ["patch", "-p1"],
            input=patch_content,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Patch applied successfully")
            self.run_tests()
            return True
        else:
            print(f"❌ Patch failed: {result.stderr}")
            return False
    
    def apply_file(self, filepath, content):
        """Apply a full file replacement."""
        # Backup existing file
        if os.path.exists(filepath):
            backup_path = f"{filepath}.ai_backup"
            subprocess.run(["cp", filepath, backup_path])
            print(f"📋 Backed up {filepath} to {backup_path}")
        
        # Write new content
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            f.write(content)
        
        print(f"✅ Updated {filepath}")
        self.run_tests()
        return True
    
    def run_tests(self, specific_test=None):
        """Run tests and report results."""
        if specific_test:
            cmd = ["pytest", specific_test, "-xvs"]
        else:
            cmd = ["pytest", "-x", "--tb=short"]
        
        print("\n🧪 Running tests...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ All tests passed!")
            return True
        else:
            print("❌ Tests failed:")
            print(result.stdout[-2000:])  # Last 2000 chars to avoid spam
            return False
    
    def update_session_log(self, action, status):
        """Log the session action."""
        with open(SESSION_LOG_FILE, 'a') as f:
            f.write(f"{self.session_id} | {datetime.now().isoformat()} | {action} | {status}\n")
    
    def interactive_mode(self):
        """Interactive mode for applying AI changes."""
        print("\n🤖 AI Sync - Interactive Mode")
        print("=" * 50)
        
        while True:
            print("\nOptions:")
            print("1. Generate context for AI")
            print("2. Apply patch from clipboard")
            print("3. Apply full file update")
            print("4. Run specific test")
            print("5. Update working set")
            print("6. Commit changes (run commit.py)")
            print("0. Exit")
            
            choice = input("\nSelect option: ").strip()
            
            if choice == '1':
                include_full = input("Include full file contents? (y/n): ").lower() == 'y'
                include_tests = input("Include test results? (y/n): ").lower() == 'y'
                context = self.generate_context(include_tests, include_full)
                
                # Save to file
                with open(AI_CONTEXT_FILE, 'w') as f:
                    f.write(context)
                print(f"\n✅ Context saved to {AI_CONTEXT_FILE}")
                print("📋 First 500 chars:")
                print(context[:500] + "...")
                
            elif choice == '2':
                print("\nPaste the patch content (end with Ctrl-D on Unix or Ctrl-Z on Windows):")
                lines = []
                while True:
                    try:
                        lines.append(input())
                    except EOFError:
                        break
                patch_content = '\n'.join(lines)
                
                if self.apply_patch(patch_content):
                    self.update_session_log("patch", "success")
                else:
                    self.update_session_log("patch", "failed")
                    
            elif choice == '3':
                filepath = input("Enter file path: ").strip()
                print("\nPaste the file content (end with Ctrl-D on Unix or Ctrl-Z on Windows):")
                lines = []
                while True:
                    try:
                        lines.append(input())
                    except EOFError:
                        break
                content = '\n'.join(lines)
                
                if self.apply_file(filepath, content):
                    self.update_session_log(f"file:{filepath}", "success")
                    # Update working set if needed
                    if filepath not in self.working_set.get('active_files', []):
                        self.working_set.setdefault('active_files', []).append(filepath)
                        self.save_working_set()
                else:
                    self.update_session_log(f"file:{filepath}", "failed")
                    
            elif choice == '4':
                test_path = input("Enter test path (or Enter for all): ").strip()
                self.run_tests(test_path if test_path else None)
                
            elif choice == '5':
                self.edit_working_set()
                
            elif choice == '6':
                print("\n🚀 Running commit.py...")
                subprocess.run(["python", "commit.py"])
                
            elif choice == '0':
                break
                
    def edit_working_set(self):
        """Edit the working set configuration."""
        print("\nCurrent working set:")
        print(f"Phase: {self.working_set.get('phase')}")
        print(f"Active files: {', '.join(self.working_set.get('active_files', []))}")
        
        if input("\nUpdate phase? (y/n): ").lower() == 'y':
            self.working_set['phase'] = input("New phase: ").strip()
            
        if input("Update active files? (y/n): ").lower() == 'y':
            files = input("Enter files (comma-separated): ").strip()
            self.working_set['active_files'] = [f.strip() for f in files.split(',')]
            
        self.save_working_set()
        
    def save_working_set(self):
        """Save working set to markdown file."""
        content = f"""## Current Focus: {self.working_set.get('phase', 'Unknown')}

### Active Files:
"""
        for f in self.working_set.get('active_files', []):
            content += f"- {f}\n"
            
        content += "\n### Next Steps:\n"
        for step in self.working_set.get('next_steps', []):
            content += f"- [ ] {step}\n"
            
        with open(WORKING_SET_FILE, 'w') as f:
            f.write(content)
        print(f"✅ Updated {WORKING_SET_FILE}")

def main():
    parser = argparse.ArgumentParser(description='AI Collaboration Sync Tool')
    parser.add_argument('--context', action='store_true', help='Generate and display context')
    parser.add_argument('--patch', type=str, help='Apply a patch file')
    parser.add_argument('--file', nargs=2, metavar=('PATH', 'CONTENT_FILE'), 
                       help='Update a file with content from another file')
    parser.add_argument('--test', type=str, help='Run specific test')
    parser.add_argument('--interactive', '-i', action='store_true', help='Interactive mode')
    
    args = parser.parse_args()
    sync = AISync()
    
    if args.interactive or len(sys.argv) == 1:
        sync.interactive_mode()
    elif args.context:
        context = sync.generate_context(include_tests=True)
        print(context)
        with open(AI_CONTEXT_FILE, 'w') as f:
            f.write(context)
        print(f"\n✅ Context saved to {AI_CONTEXT_FILE}")
    elif args.patch:
        with open(args.patch, 'r') as f:
            sync.apply_patch(f.read())
    elif args.file:
        with open(args.file[1], 'r') as f:
            sync.apply_file(args.file[0], f.read())
    elif args.test:
        sync.run_tests(args.test)

if __name__ == "__main__":
    main()
