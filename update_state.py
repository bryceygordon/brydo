#!/usr/bin/env python3
import re
import os
import yaml

# --- CONFIGURATION ---
STATE_FILE = "PROJECT_STATE.md"
SYNC_CONFIG_FILE = "sync_config.yaml"

# --- NEW: Default content for the files ---
DEFAULT_SYNC_CONFIG = {
    'files_to_embed': [],
    'files_to_ignore': [
        '.git', '.vscode', '__pycache__', 'node_modules',
        'dist', 'build', '*.pyc', '*.log', STATE_FILE, SYNC_CONFIG_FILE
    ]
}

DEFAULT_STATE_FILE_CONTENT = """
# Project State

## File Structure

This diagram shows the current structure of the project directory.

###--- START: FILE_STRUCTURE ---###
```
File structure will be generated here.
```
###--- END: FILE_STRUCTURE ---###

## Synced Files

Below is the content of the files that are being synced with this state file.

"""

def load_yaml_file(filename):
    """Loads a YAML file. If it doesn't exist, it creates it with default content."""
    if not os.path.exists(filename):
        print(f"'{filename}' not found. Creating a default one.")
        save_yaml_file(filename, DEFAULT_SYNC_CONFIG)
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except yaml.YAMLError as e:
        print(f"Error parsing YAML file {filename}: {e}")
        return None

def save_yaml_file(filename, data):
    """Saves data to a YAML file."""
    with open(filename, 'w', encoding='utf-8') as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False)

def read_text_from_file(filename):
    """Reads a text file. If it doesn't exist, it creates it with default content."""
    if not os.path.exists(filename):
        print(f"'{filename}' not found. Creating a default one.")
        save_text_to_file(filename, DEFAULT_STATE_FILE_CONTENT)
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return f.read()
    except IOError:
        return None

def save_text_to_file(filename, content):
    """Saves content to a text file."""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

def generate_file_structure_diagram(root_path, ignore_list):
    """Generates a text-based diagram of the file structure."""
    diagram = "```\n"
    diagram += f"{os.path.basename(root_path)}/\n"

    for root, dirs, files in os.walk(root_path, topdown=True):
        dirs[:] = [d for d in dirs if d not in ignore_list]
        files[:] = [f for f in files if f not in ignore_list]

        level = root.replace(root_path, '').count(os.sep)
        indent = '│   ' * (level)

        sorted_items = sorted(dirs) + sorted(files)
        for i, name in enumerate(sorted_items):
            sub_indent = '└── ' if i == len(sorted_items) - 1 else '├── '
            diagram += f"{indent}{sub_indent}{name}\n"

    diagram += "```"
    return diagram

def get_file_content(filename):
    """Reads the entire content of a file."""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Warning: Could not find file {filename} to embed. Skipping.")
        return None

def discover_and_update_config(config):
    """Scans for new files and updates the sync_config.yaml file."""
    files_to_embed = config.get('files_to_embed', [])
    files_to_ignore = config.get('files_to_ignore', [])

    known_and_ignored = set(files_to_embed) | set(files_to_ignore)
    untracked_files = []
    for root, dirs, files in os.walk('.', topdown=True):
        # Filter directories and files to ignore
        dirs[:] = [d for d in dirs if d not in files_to_ignore]
        files[:] = [f for f in files if f not in files_to_ignore]

        for name in files:
            filepath = os.path.join(root, name).replace('.\\', '/').lstrip('./')
            if filepath not in known_and_ignored:
                untracked_files.append(filepath)

    if not untracked_files:
        return True, False  # Proceed with sync, no config changes

    print("Found untracked files...")
    config_changed = False
    manual_add_required = False

    for filename in sorted(untracked_files):
        choice = input(f"  -> Found '{filename}'. Sync this file? (y/n/i)gnore: ").lower()

        if choice == 'y':
            print("\nPlease add the following block to your PROJECT_STATE.md file, then re-run the script.\n")
            print("-" * 3)
            print(f"### `{filename}`")
            print(f"###--- START: {filename} ---###")
            print(f"")
            print(f"###--- END: {filename} ---###")
            print("-" * 3)

            config['files_to_embed'].append(filename)
            config_changed = True
            manual_add_required = True

        elif choice == 'i':
            config['files_to_ignore'].append(filename)
            config_changed = True
            print(f"Added '{filename}' to the ignore list in {SYNC_CONFIG_FILE}.")

    if config_changed:
        save_yaml_file(SYNC_CONFIG_FILE, config)
        print(f"'{SYNC_CONFIG_FILE}' has been updated.")

    # If a file was added to embed, we need the user to manually add the block
    return not manual_add_required, config_changed


def update_state_file(config):
    """Updates the main PROJECT_STATE.md file."""
    state_content = read_text_from_file(STATE_FILE)
    if not state_content:
        print(f"Error: {STATE_FILE} not found or is empty. Aborting.")
        return

    # Update file structure diagram
    print("  -> Generating file structure diagram...")
    ignore_list = config.get('files_to_ignore', [])
    diagram_content = generate_file_structure_diagram('.', ignore_list)
    pattern = re.compile(r"(###--- START: FILE_STRUCTURE ---###\n)(.*?)(\n###--- END: FILE_STRUCTURE ---###)", re.DOTALL)
    state_content, num_replacements = pattern.subn(f"\\1{diagram_content}\\3", state_content)
    if num_replacements == 0:
        print(f"Warning: Could not find FILE_STRUCTURE markers. Skipping diagram update.")

    # Update embedded files
    files_to_embed = config.get('files_to_embed', [])
    for filename in files_to_embed:
        print(f"  -> Processing {filename}...")
        source_content = get_file_content(filename)
        if source_content is None: continue

        pattern = re.compile(f"(###--- START: {re.escape(filename)} ---###\n)(.*?)(\n###--- END: {re.escape(filename)} ---###)", re.DOTALL)

        replacement_block = f"\n{source_content.strip()}\n"

        def replacer(match):
            return match.group(1) + replacement_block + match.group(3)

        state_content, num_replacements = pattern.subn(replacer, state_content)

        if num_replacements == 0:
            print(f"Warning: Could not find markers for {filename} in {STATE_FILE}. Skipping.")

    print(f"\nWriting updated content back to {STATE_FILE}...")
    save_text_to_file(STATE_FILE, state_content)
    print("Done.")

if __name__ == "__main__":
    sync_config = load_yaml_file(SYNC_CONFIG_FILE)
    if not sync_config:
        print(f"Error: Could not load or create {SYNC_CONFIG_FILE}. Aborting.")
    else:
        should_proceed, config_changed = discover_and_update_config(sync_config)
        if should_proceed:
            print("\nStarting state file sync...")
            update_state_file(sync_config)
        elif config_changed:
             print("\nConfiguration has been changed. Please review the changes and re-run the script to sync.")
