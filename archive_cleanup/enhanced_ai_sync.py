#!/usr/bin/env python3
"""
enhanced_ai_sync.py - Create the new AI Sync tool for Python script workflow
"""
import os

CONTENT = '''#!/usr/bin/env python3
"""
AI Collaboration Sync Tool - Enhanced for Python Script Workflow
Optimizes the workflow between human and AI development.
"""
import subprocess
import sys
import os
import re
import yaml
import json
from datetime import datetime
from pathlib import Path
import argparse
import tempfile
import hashlib

# Configuration
WORKING_SET_FILE = "WORKING_SET.md"
AI_CONTEXT_FILE = "AI_CONTEXT.md"
SESSION_LOG_FILE = "AI_SESSIONS.log"
SCRIPTS_DIR = "ai_scripts"

class AISync:
    def __init__(self):
        self.working_set = self.load_working_set()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.ensure_scripts_dir()
        
    def ensure_scripts_dir(self):
        """Ensure the scripts directory exists."""
        if not os.path.exists(SCRIPTS_DIR):
            os.makedirs(SCRIPTS_DIR)
            print(f"✅ Created {SCRIPTS_DIR} directory for AI scripts")
    
    def load_working_set(self):
        """Load the current working set configuration."""
        if not os.path.exists(WORKING_SET_FILE):
            return {
                'phase': 'Unknown',
                'active_files': [],
                'focus': 'General development',
                'next_steps': [],
                'current_feature': None
            }
        
        with open(WORKING_SET_FILE, 'r') as f:
            content = f.read()
            
        working_set = {}
        phase_match = re.search(r'## Current Focus: (.+)', content)
        if phase_match:
            working_set['phase'] = phase_match.group(1)
            
        if '### Active Files:' in content:
            files_section = content.split('### Active Files:')[1].split('###')[0]
            active_files = re.findall(r'- (.+?)(?:\\s*\\(.+?\\))?$', files_section, re.MULTILINE)
            working_set['active_files'] = [f.strip() for f in active_files]
            
        if '### Current Feature:' in content:
            feature_section = content.split('### Current Feature:')[1].split('###')[0]
            working_set['current_feature'] = feature_section.strip()
            
        return working_set
    
    def generate_context(self, include_tests=False, include_full_files=False):
        """Generate minimal context for AI."""
        context = []
        
        # Current working phase and feature
        context.append(f"## Current Phase: {self.working_set.get('phase', 'Unknown')}\\n")
        if self.working_set.get('current_feature'):
            context.append(f"## Current Feature: {self.working_set.get('current_feature')}\\n")
        
        # Recent git commits
        git_log = subprocess.run(
            ["git", "log", "-n", "5", '--pretty=format:- %h %s (%cr)'],
            capture_output=True, text=True
        ).stdout.strip()
        context.append("## Recent Commits:\\n```\\n" + git_log + "\\n```\\n")
        
        # Active files content or structure
        context.append("## Active Files:\\n")
        for filepath in self.working_set.get('active_files', []):
            if os.path.exists(filepath):
                if include_full_files:
                    with open(filepath, 'r') as f:
                        content = f.read()
                    context.append(f"### {filepath}\\n```python\\n{content}\\n```\\n")
                else:
                    structure = self.extract_structure(filepath)
                    context.append(f"### {filepath} (structure only)\\n```\\n{structure}\\n```\\n")
        
        # Test results if requested
        if include_tests:
            test_output = subprocess.run(
                ["pytest", "-v", "--tb=short"],
                capture_output=True, text=True
            ).stdout
            context.append(f"## Test Results:\\n```\\n{test_output}\\n```\\n")
        
        # Current roadmap items
        if os.path.exists("ROADMAP.md"):
            with open("ROADMAP.md", 'r') as f:
                roadmap = f.read()
            current_section = re.search(r'### 🔧 Current:.*?(?=###|$)', roadmap, re.DOTALL)
            if current_section:
                context.append(f"## Current Roadmap Section:\\n```\\n{current_section.group(0)}\\n```\\n")
        
        return '\\n'.join(context)
    
    def extract_structure(self, filepath):
        """Extract class and function definitions from a Python file."""
        if not filepath.endswith('.py'):
            return "# Non-Python file"
            
        with open(filepath, 'r') as f:
            lines = f.readlines()
            
        structure = []
        for i, line in enumerate(lines):
            if line.strip().startswith(('def ', 'class ', 'async def ')):
                structure.append(line.rstrip())
                if i + 1 < len(lines) and '"""' in lines[i + 1]:
                    structure.append(lines[i + 1].rstrip())
                    for j in range(i + 2, min(i + 10, len(lines))):
                        structure.append(lines[j].rstrip())
                        if '"""' in lines[j]:
                            break
        
        return '\\n'.join(structure) if structure else "# Empty or no functions/classes found"
    
    def apply_script(self, script_content, script_name=None):
        """Apply a Python script for targeted updates."""
        if not script_name:
            script_name = f"update_{self.session_id}.py"
        
        script_path = os.path.join(SCRIPTS_DIR, script_name)
        
        # Save the script
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        print(f"📝 Saved script to {script_path}")
        
        # Make it executable
        os.chmod(script_path, 0o755)
        
        # Run the script
        print(f"🚀 Executing {script_name}...")
        result = subprocess.run(
            ["python", script_path],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Script executed successfully")
            print(result.stdout)
            self.update_session_log(f"script:{script_name}", "success")
            
            # Archive successful script
            self.archive_script(script_path, success=True)
            return True
        else:
            print(f"❌ Script failed with error:")
            print(result.stderr)
            self.update_session_log(f"script:{script_name}", "failed")
            
            # Archive failed script for debugging
            self.archive_script(script_path, success=False)
            return False
    
    def archive_script(self, script_path, success=True):
        """Archive executed scripts for future reference."""
        archive_dir = os.path.join(SCRIPTS_DIR, "archive", "success" if success else "failed")
        os.makedirs(archive_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"{timestamp}_{os.path.basename(script_path)}"
        archive_path = os.path.join(archive_dir, archive_name)
        
        os.rename(script_path, archive_path)
        print(f"📦 Archived to {archive_path}")
    
    def validate_script(self, script_content):
        """Validate that a script follows our conventions."""
        required_elements = [
            '#!/usr/bin/env python3',
            'def ',
            'if __name__ == "__main__":',
            'pytest'  # Should run tests
        ]
        
        missing = [elem for elem in required_elements if elem not in script_content]
        
        if missing:
            print(f"⚠️ Warning: Script may be missing: {', '.join(missing)}")
            return False
        return True
    
    def create_rollback_script(self, files_affected):
        """Create a rollback script for the affected files."""
        rollback_content = """#!/usr/bin/env python3
\"\"\"
Rollback script - restores files to their previous state
\"\"\"
import os
import shutil

def rollback():
    backups = {
"""
        for filepath in files_affected:
            backup_path = f"{filepath}.ai_backup"
            if os.path.exists(backup_path):
                rollback_content += f'        "{filepath}": "{backup_path}",\\n'
        
        rollback_content += """    }
    
    for original, backup in backups.items():
        if os.path.exists(backup):
            print(f"Restoring {original}...")
            shutil.copy2(backup, original)
            print(f"✅ Restored {original}")
        else:
            print(f"⚠️ No backup found for {original}")

if __name__ == "__main__":
    rollback()
"""
        
        rollback_path = os.path.join(SCRIPTS_DIR, f"rollback_{self.session_id}.py")
        with open(rollback_path, 'w') as f:
            f.write(rollback_content)
        os.chmod(rollback_path, 0o755)
        
        print(f"🔄 Rollback script created: {rollback_path}")
        return rollback_path
    
    def run_tests(self, specific_test=None):
        """Run tests and report results."""
        if specific_test:
            cmd = ["pytest", specific_test, "-xvs"]
        else:
            cmd = ["pytest", "-x", "--tb=short"]
        
        print("\\n🧪 Running tests...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ All tests passed!")
            return True
        else:
            print("❌ Tests failed:")
            print(result.stdout[-2000:])
            return False
    
    def update_session_log(self, action, status):
        """Log the session action."""
        with open(SESSION_LOG_FILE, 'a') as f:
            entry = {
                "session_id": self.session_id,
                "timestamp": datetime.now().isoformat(),
                "action": action,
                "status": status
            }
            f.write(json.dumps(entry) + "\\n")
    
    def interactive_mode(self):
        """Interactive mode for applying AI changes."""
        print("\\n🤖 AI Sync - Interactive Mode (Enhanced)")
        print("=" * 50)
        
        while True:
            print("\\nOptions:")
            print("1. Generate context for AI")
            print("2. Apply Python update script")
            print("3. Apply patch (legacy)")
            print("4. Run specific test")
            print("5. Update working set")
            print("6. View recent scripts")
            print("7. Run rollback script")
            print("8. Commit changes (run commit.py)")
            print("0. Exit")
            
            choice = input("\\nSelect option: ").strip()
            
            if choice == '1':
                include_full = input("Include full file contents? (y/n): ").lower() == 'y'
                include_tests = input("Include test results? (y/n): ").lower() == 'y'
                context = self.generate_context(include_tests, include_full)
                
                with open(AI_CONTEXT_FILE, 'w') as f:
                    f.write(context)
                print(f"\\n✅ Context saved to {AI_CONTEXT_FILE}")
                print("📋 First 500 chars:")
                print(context[:500] + "...")
                
            elif choice == '2':
                input_method = input("Choose input method - (f)ile, (e)ditor, or (m)ultiline paste? ").lower()
                
                if input_method == 'f':
                    filename = input("Enter script filename: ").strip()
                    try:
                        with open(filename, 'r') as f:
                            script_content = f.read()
                    except FileNotFoundError:
                        print(f"❌ File {filename} not found")
                        continue
                elif input_method == 'e':
                    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                        f.write("#!/usr/bin/env python3\\n")
                        f.write('"""\\n')
                        f.write("AI Update Script - describe changes here\\n")
                        f.write('"""\\n\\n')
                        f.write("import os\\n\\n")
                        f.write("def main():\\n")
                        f.write("    # Your changes here\\n")
                        f.write("    pass\\n\\n")
                        f.write('if __name__ == "__main__":\\n')
                        f.write("    main()\\n")
                        f.write("    os.system('pytest -xvs')\\n")
                        temp_file = f.name
                    
                    subprocess.run([os.environ.get('EDITOR', 'nano'), temp_file])
                    with open(temp_file, 'r') as f:
                        script_content = f.read()
                    os.unlink(temp_file)
                else:
                    print("\\nPaste the script content, then type 'END' on a new line to finish:")
                    lines = []
                    while True:
                        line = input()
                        if line == 'END':
                            break
                        lines.append(line)
                    script_content = '\\n'.join(lines)
                
                if self.validate_script(script_content):
                    script_name = input("Enter script name (or press Enter for auto): ").strip()
                    self.apply_script(script_content, script_name if script_name else None)
                else:
                    if input("Script validation warnings. Continue anyway? (y/n): ").lower() == 'y':
                        self.apply_script(script_content)
                        
            elif choice == '3':
                # Legacy patch support
                print("Note: Consider using Python scripts for better reliability")
                # ... existing patch code ...
                
            elif choice == '4':
                test_path = input("Enter test path (or Enter for all): ").strip()
                self.run_tests(test_path if test_path else None)
                
            elif choice == '5':
                self.edit_working_set()
                
            elif choice == '6':
                self.view_recent_scripts()
                
            elif choice == '7':
                self.run_rollback()
                
            elif choice == '8':
                print("\\n🚀 Running commit.py...")
                subprocess.run(["python", "commit.py"])
                
            elif choice == '0':
                break
    
    def view_recent_scripts(self):
        """View recently executed scripts."""
        for subdir in ['success', 'failed']:
            dir_path = os.path.join(SCRIPTS_DIR, 'archive', subdir)
            if os.path.exists(dir_path):
                scripts = sorted(os.listdir(dir_path))[-5:]
                if scripts:
                    print(f"\\n📁 Recent {subdir} scripts:")
                    for script in scripts:
                        print(f"  - {script}")
    
    def run_rollback(self):
        """Run the most recent rollback script."""
        rollback_scripts = [f for f in os.listdir(SCRIPTS_DIR) if f.startswith('rollback_')]
        if not rollback_scripts:
            print("❌ No rollback scripts found")
            return
        
        latest = sorted(rollback_scripts)[-1]
        rollback_path = os.path.join(SCRIPTS_DIR, latest)
        
        if input(f"Run {latest}? (y/n): ").lower() == 'y':
            subprocess.run(["python", rollback_path])
    
    def edit_working_set(self):
        """Edit the working set configuration."""
        print("\\nCurrent working set:")
        print(f"Phase: {self.working_set.get('phase')}")
        print(f"Feature: {self.working_set.get('current_feature')}")
        print(f"Active files: {', '.join(self.working_set.get('active_files', []))}")
        
        if input("\\nUpdate phase? (y/n): ").lower() == 'y':
            self.working_set['phase'] = input("New phase: ").strip()
            
        if input("Update current feature? (y/n): ").lower() == 'y':
            self.working_set['current_feature'] = input("New feature: ").strip()
            
        if input("Update active files? (y/n): ").lower() == 'y':
            files = input("Enter files (comma-separated): ").strip()
            self.working_set['active_files'] = [f.strip() for f in files.split(',')]
            
        self.save_working_set()
    
    def save_working_set(self):
        """Save working set to markdown file."""
        content = f"""## Current Focus: {self.working_set.get('phase', 'Unknown')}

### Current Feature:
{self.working_set.get('current_feature', 'None')}

### Active Files:
"""
        for f in self.working_set.get('active_files', []):
            content += f"- {f}\\n"
            
        content += "\\n### Next Steps:\\n"
        for step in self.working_set.get('next_steps', []):
            content += f"- [ ] {step}\\n"
            
        with open(WORKING_SET_FILE, 'w') as f:
            f.write(content)
        print(f"✅ Updated {WORKING_SET_FILE}")

def main():
    parser = argparse.ArgumentParser(description='AI Collaboration Sync Tool - Enhanced')
    parser.add_argument('--context', action='store_true', help='Generate and display context')
    parser.add_argument('--script', type=str, help='Apply a Python update script')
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
        print(f"\\n✅ Context saved to {AI_CONTEXT_FILE}")
    elif args.script:
        with open(args.script, 'r') as f:
            sync.apply_script(f.read(), os.path.basename(args.script))
    elif args.test:
        sync.run_tests(args.test)

if __name__ == "__main__":
    main()
'''

with open('ai_sync.py', 'w') as f:
    f.write(CONTENT)

print("✅ Created enhanced ai_sync.py with Python script workflow support")
os.chmod('ai_sync.py', 0o755)
