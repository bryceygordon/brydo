#!/usr/bin/env python3
"""
Fix script to resolve the bd init default directory issue.
The problem is that the brydo_config is loading an existing config file that has the old test path.
"""
import os
import json
from pathlib import Path

def main():
    print("🔧 Fixing bd init default directory issue...")
    
    # The issue is likely that there's an existing ~/.brydo_config file with the wrong path
    config_file = Path.home() / ".brydo_config"
    
    print(f"Checking for existing config file at: {config_file}")
    
    if config_file.exists():
        print("📄 Found existing config file. Contents:")
        with open(config_file, 'r') as f:
            content = f.read()
            print(content)
        
        # Load and check the config
        try:
            config_data = json.loads(content)
            current_dir = config_data.get("todo_directory", "NOT SET")
            print(f"Current configured directory: {current_dir}")
            
            if "pytest" in current_dir or "tmp" in current_dir:
                print("🚫 Found test directory in config! Resetting to home directory...")
                
                # Reset to proper home directory
                config_data["todo_directory"] = str(Path.home())
                
                # Write back the corrected config
                with open(config_file, 'w') as f:
                    json.dump(config_data, f, indent=2)
                
                print("✅ Updated config file with correct home directory")
                print(f"New directory: {config_data['todo_directory']}")
            else:
                print("✅ Config directory looks correct")
                
        except json.JSONDecodeError:
            print("⚠️ Config file is corrupted. Removing it...")
            config_file.unlink()
            print("✅ Removed corrupted config file")
    else:
        print("✅ No existing config file found - this is good for fresh start")
    
    # Also check if there are any environment variables or other factors
    print(f"\nEnvironment check:")
    print(f"HOME: {os.environ.get('HOME', 'NOT SET')}")
    print(f"Path.home(): {Path.home()}")
    
    # Test the BrydoConfig directly
    print("\n🧪 Testing BrydoConfig directly:")
    try:
        from otm.brydo_config import BrydoConfig
        config = BrydoConfig()
        print(f"BrydoConfig.get_directory(): {config.get_directory()}")
        print(f"BrydoConfig.get_todo_path(): {config.get_todo_path()}")
        
        # If it's still showing pytest path, we need to fix the class
        if "pytest" in config.get_directory():
            print("🚫 BrydoConfig is still returning pytest path!")
            print("This suggests the DEFAULT_CONFIG in brydo_config.py needs to be fixed")
            
            # Let's check the actual file
            config_py_path = "src/otm/brydo_config.py"
            if os.path.exists(config_py_path):
                with open(config_py_path, 'r') as f:
                    content = f.read()
                    print("\n📄 Current DEFAULT_CONFIG in brydo_config.py:")
                    # Extract the DEFAULT_CONFIG section
                    import re
                    match = re.search(r'DEFAULT_CONFIG = \{[^}]+\}', content, re.DOTALL)
                    if match:
                        print(match.group())
                    else:
                        print("Could not find DEFAULT_CONFIG")
        else:
            print("✅ BrydoConfig is working correctly")
            
    except Exception as e:
        print(f"❌ Error testing BrydoConfig: {e}")
    
    print("\n" + "="*50)
    print("Now try running 'bd init' again to see if it shows the correct default directory")

if __name__ == "__main__":
    main()
