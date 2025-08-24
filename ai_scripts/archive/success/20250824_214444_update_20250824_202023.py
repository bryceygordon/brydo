#!/usr/bin/env python3
"""
Fixes the root cause of the test failures by patching src/otm/config.py
and src/otm/cli.py.

This script resolves the TypeError revealed by the diagnostic run by:
1.  Updating the Config class to correctly parse the 'colors' section from
    the todo.txt file.
2.  Updating the 'query' and 'list' commands in the CLI to pass the loaded
    color configuration to the ColorizedDisplay object.
"""
import os
import re
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.bak"
        shutil.copy2(filepath, backup_path)
        print(f"Created backup at {backup_path}")

def patch_config_py(filepath="src/otm/config.py"):
    """Patches the Config class to load color configurations."""
    print(f"Patching {filepath} to load color config...")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {filepath} not found.")
        return False

    # Add colors_config to __init__
    init_target = "self.queries_config = {}"
    init_replacement = "self.queries_config = {}\n        self.colors_config = {}"
    content = content.replace(init_target, init_replacement)

    # Add logic to parse the colors section
    parse_target = "queries_content = self._extract_section(content, 'queries', is_yaml=True)"
    parse_replacement = "queries_content = self._extract_section(content, 'queries', is_yaml=True)\n"
    parse_replacement += "            colors_content = self._extract_section(content, 'colors', is_yaml=True)"
    content = content.replace(parse_target, parse_replacement)

    # Add logic to load the YAML content
    load_target = "if queries_content: self.queries_config = yaml.safe_load('\\n'.join(queries_content)) or {}"
    load_replacement = load_target + "\n"
    load_replacement += "            if colors_content: self.colors_config = yaml.safe_load('\\n'.join(colors_content)) or {}"
    content = content.replace(load_target, load_replacement)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Successfully patched {filepath}.")
        return True
    except IOError as e:
        print(f"Error writing to {filepath}: {e}")
        return False

def patch_cli_py(filepath="src/otm/cli.py"):
    """Patches the CLI to use the color configuration."""
    print(f"Patching {filepath} to use color config...")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {filepath} not found.")
        return False

    # Fix the 'query' command
    query_target = "display = ColorizedDisplay()"
    query_replacement = "display = ColorizedDisplay(config.colors_config)"
    content = content.replace(query_target, query_replacement, 1) # Only replace in query

    # Fix the 'list' command
    list_target = "tasks = get_tasks(filepath, tag_filter=tag)"
    list_replacement = "config = Config(filepath)\n        tasks = get_tasks(filepath, tag_filter=tag)"
    content = content.replace(list_target, list_replacement)
    
    list_display_target = "display = ColorizedDisplay()"
    list_display_replacement = "display = ColorizedDisplay(config.colors_config)"
    content = content.replace(list_display_target, list_display_replacement)

    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Successfully patched {filepath}.")
        return True
    except IOError as e:
        print(f"Error writing to {filepath}: {e}")
        return False

def main():
    """Main function to apply patches and run tests."""
    print("Applying final patches to fix TypeError...")
    
    config_ok = patch_config_py()
    cli_ok = patch_cli_py()
    
    if config_ok and cli_ok:
        print("\nAll patches applied. Running tests...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The project is fully repaired!")
        else:
            print("\n❌ Tests still failed. This is unexpected.")
    else:
        print("\nPatching failed. Tests were not run.")

if __name__ == "__main__":
    main()
