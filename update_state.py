#!/usr/bin/env python3
import re
import os
import yaml

# --- CONFIGURATION ---
STATE_FILE = "PROJECT_STATE.md"
SYNC_CONFIG_FILE = "sync_config.yaml"
# The single, permanent marker to find in the state file.
SYNC_POINT_MARKER = "###>>> BRYDO-SYNC-POINT <<<###"

# --- Default content for the files ---
DEFAULT_SYNC_CONFIG = {
    'files_to_embed': [],
    'files_to_ignore': [
        '.git', '.vscode', '__pycache__', 'node_modules', 'dist', 'build',
        '*.pyc', '*.log', STATE_FILE, SYNC_CONFIG_FILE, '*.tmp', '.venv'
    ]
}

DEFAULT_STATE_FILE_CONTENT = f"""
# Project State

## File Structure

This diagram shows the current structure of the project directory.

###--- START: FILE_STRUCTURE ---###

File structure will be generated here.

###--- END: FILE_STRUCTURE ---###

## Synced Files

{SYNC_POINT_MARKER}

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
    # Adjust root path for display if it's the current directory
    display_root = os.path.basename(os.path.abspath(root_path))
    diagram = f"```\n{display_root}/\n"

    for root, dirs, files in os.walk(root_path, topdown=True):
        # Filter directories and files based on ignore list
        dirs[:] = [d for d in dirs if d not in ignore_list and not d.startswith('.')]
        files[:] = [f for f in files if f not in ignore_list and not f.startswith('.')]

        level = root.replace(root_path, '').count(os.sep)
        indent = '│   ' * (level)
        
        # Combine and sort all items for consistent ordering
        items = sorted(dirs) + sorted(files)
        for i, name in enumerate(items):
            connector = '└── ' if i == len(items) - 1 else '├── '
            diagram += f"{indent}{connector}{name}\n"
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

def discover_orphaned_files(config):
    """Checks for synced files that no longer exist and prompts for removal."""
    files_to_embed = config.get('files_to_embed', [])
    orphaned_files = [f for f in files_to_embed if not os.path.exists(f)]
    
    if not orphaned_files:
        return set(), False

    print("\nFound orphaned files (synced files that no longer exist)...")
    files_to_remove = set()
    config_changed = False

    for filename in orphaned_files:
        choice = input(f"  -> Synced file '{filename}' no longer exists. Remove from sync? (y/n): ").lower()
        if choice == 'y':
            files_to_remove.add(filename)
            config_changed = True

    if config_changed:
        # Filter the list in place
        config['files_to_embed'] = [f for f in files_to_embed if f not in files_to_remove]
        print(f"Updated config to remove {len(files_to_remove)} orphaned file(s).")
    
    return files_to_remove, config_changed

def discover_new_files(config):
    """Scans for new files and prompts the user for action."""
    files_to_embed = set(config.get('files_to_embed', []))
    files_to_ignore = set(config.get('files_to_ignore', []))
    known_files = files_to_embed | files_to_ignore

    untracked_files = []
    for root, dirs, files in os.walk('.', topdown=True):
        dirs[:] = [d for d in dirs if d not in files_to_ignore and not d.startswith('.')]
        files[:] = [f for f in files if f not in files_to_ignore and not f.startswith('.')]
        for name in files:
            filepath = os.path.join(root, name).replace('.\\', '/').lstrip('./')
            if filepath not in known_files:
                untracked_files.append(filepath)

    if not untracked_files:
        return [], False

    print("\nFound untracked files...")
    newly_embedded_files = []
    config_changed = False

    for filename in sorted(untracked_files):
        choice = input(f"  -> Found '{filename}'. Sync this file? (y/n/i)gnore: ").lower()
        if choice == 'y':
            newly_embedded_files.append(filename)
            config.setdefault('files_to_embed', []).append(filename)
            config_changed = True
        elif choice == 'i':
            config.setdefault('files_to_ignore', []).append(filename)
            config_changed = True
            print(f"Added '{filename}' to the ignore list.")

    return newly_embedded_files, config_changed

def update_state_file(config, newly_embedded_files, files_to_remove):
    """Updates the main PROJECT_STATE.md file."""
    state_content = read_text_from_file(STATE_FILE)
    if not state_content:
        print(f"Error: {STATE_FILE} not found or is empty. Aborting.")
        return

    # 1. Remove orphaned file sections
    if files_to_remove:
        print("  -> Removing orphaned file sections...")
        for filename in files_to_remove:
            # This regex removes the title, start fence, content, and end fence.
            pattern = re.compile(
                f"\n?### `{re.escape(filename)}`.*?(###--- END: {re.escape(filename)} ---###\n)",
                re.DOTALL
            )
            state_content, num_replacements = pattern.subn("", state_content)
            if num_replacements == 0:
                print(f"Warning: Could not find section for orphaned file {filename} to remove it.")

    # 2. Inject fences for newly added files
    if newly_embedded_files:
        if SYNC_POINT_MARKER not in state_content:
            print(f"\nError: Sync marker '{SYNC_POINT_MARKER}' not found in {STATE_FILE}.")
            print("Please add it where you want new files to be inserted and re-run.")
            return

        print("  -> Injecting new file fences...")
        fence_blocks = []
        for filename in newly_embedded_files:
            fence_blocks.append(
                f"\n### `{filename}`\n"
                f"###--- START: {filename} ---###\n"
                f"\n"
                f"###--- END: {filename} ---###\n"
            )
        
        state_content = state_content.replace(
            SYNC_POINT_MARKER,
            f"{SYNC_POINT_MARKER}\n{''.join(fence_blocks)}"
        )

    # 3. Update file structure diagram
    print("  -> Generating file structure diagram...")
    ignore_list = config.get('files_to_ignore', [])
    diagram_content = generate_file_structure_diagram('.', ignore_list)
    pattern = re.compile(r"(###--- START: FILE_STRUCTURE ---###\n)(.*?)(\n###--- END: FILE_STRUCTURE ---###)", re.DOTALL)
    state_content, _ = pattern.subn(f"\\1{diagram_content}\\3", state_content)

    # 4. Update all embedded files
    files_to_embed = config.get('files_to_embed', [])
    for filename in files_to_embed:
        print(f"  -> Processing {filename}...")
        source_content = get_file_content(filename)
        if source_content is None: continue

        pattern = re.compile(f"(###--- START: {re.escape(filename)} ---###\n)(.*?)(\n###--- END: {re.escape(filename)} ---###)", re.DOTALL)
        replacement_block = f"\n{source_content.strip()}\n"
        state_content, num_replacements = pattern.subn(lambda m: m.group(1) + replacement_block + m.group(3), state_content)
        if num_replacements == 0:
            print(f"Warning: Could not find markers for {filename}.")

    print(f"\nWriting updated content back to {STATE_FILE}...")
    save_text_to_file(STATE_FILE, state_content)
    print("Done.")

if __name__ == "__main__":
    sync_config = load_yaml_file(SYNC_CONFIG_FILE)
    if not sync_config:
        print(f"Error: Could not load or create {SYNC_CONFIG_FILE}. Aborting.")
    else:
        # First, find and handle orphans
        orphans_to_remove, orphans_changed_config = discover_orphaned_files(sync_config)
        
        # Then, discover new files with the potentially updated config
        new_files, new_files_changed_config = discover_new_files(sync_config)
        
        # If either process changed the config, save it
        if orphans_changed_config or new_files_changed_config:
            save_yaml_file(SYNC_CONFIG_FILE, sync_config)
            print(f"\n'{SYNC_CONFIG_FILE}' has been updated.")

        # Always run the main update function to sync content and structure
        print("\nStarting state file sync...")
        update_state_file(sync_config, new_files, orphans_to_remove)
