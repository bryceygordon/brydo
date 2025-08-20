#!/usr/bin/env python3
import subprocess
import sys
import re
import os
from venv import create

# --- CONFIGURATION ---
STATE_FILE = "PROJECT_STATE.md"
GITIGNORE_CONTENT = """
# Python artifacts
__pycache__/
*.pyc
*.pyo
*.pyd

# Virtual Environment
.venv/

# Build and distribution artifacts
build/
dist/
*.egg-info/

# Local configuration files
.vscode/
*.env
*.log
"""

# ... (The CONVENTIONAL_COMMIT_TYPES list, run_command, and setup_environment functions remain unchanged) ...
CONVENTIONAL_COMMIT_TYPES = [
    "feat",     # A new feature
    "fix",      # A bug fix
    "docs",     # Documentation only changes
    "style",    # Changes that do not affect the meaning of the code (white-space, etc)
    "refactor", # A code change that neither fixes a bug nor adds a feature
    "perf",     # A code change that improves performance
    "test",     # Adding missing tests or correcting existing tests
    "chore",    # Changes to the build process or auxiliary tools
]

def run_command(command, capture=True, check=False):
    """Runs a command, captures its output, and can check for errors."""
    print(f"--- Running: {' '.join(command)} ---")
    try:
        result = subprocess.run(
            command,
            capture_output=capture,
            text=True,
            check=check
        )
        if capture:
            if result.stdout:
                print(result.stdout.strip())
            if result.stderr:
                print(result.stderr.strip(), file=sys.stderr)
        return result
    except FileNotFoundError:
        print(f"Error: Command '{command[0]}' not found. Is it installed and in your PATH?", file=sys.stderr)
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"Command failed with exit code {e.returncode}. Aborting.", file=sys.stderr)
        sys.exit(1)


def setup_environment():
    """Checks for and sets up Git, .gitignore, and Python virtual environment."""
    print("--- Checking project setup ---")

    # 1. Check for Git repository
    if not os.path.isdir(".git"):
        print("No Git repository found. Initializing a new one.")
        run_command(["git", "init"])
    else:
        print("Git repository already exists.")

    # 2. Check for .gitignore file (NEW)
    if not os.path.exists(".gitignore"):
        print("'.gitignore' not found. Creating a default one.")
        with open(".gitignore", 'w', encoding='utf-8') as f:
            f.write(GITIGNORE_CONTENT.strip())
    else:
        print("'.gitignore' file already exists.")

    # 3. Check for Git user configuration
    try:
        name_proc = subprocess.run(["git", "config", "user.name"], capture_output=True, text=True, check=True)
        user_name = name_proc.stdout.strip()
        if not user_name: raise subprocess.CalledProcessError(1, "git config user.name")
        print(f"Git user name is set to: {user_name}")
    except subprocess.CalledProcessError:
        print("Git user name is not set.")
        user_name = input("Please enter your Git user name: ")
        run_command(["git", "config", "user.name", user_name])

    try:
        email_proc = subprocess.run(["git", "config", "user.email"], capture_output=True, text=True, check=True)
        user_email = email_proc.stdout.strip()
        if not user_email: raise subprocess.CalledProcessError(1, "git config user.email")
        print(f"Git user email is set to: {user_email}")
    except subprocess.CalledProcessError:
        print("Git user email is not set.")
        user_email = input("Please enter your Git user email: ")
        run_command(["git", "config", "user.email", user_email])

    # 4. Check for Python virtual environment
    if not os.path.isdir(".venv"):
        print("No virtual environment found. Creating one...")
        try:
            create(".venv", with_pip=True)
            print("\nVirtual environment '.venv' created successfully.")
            print("To activate it, run:")
            if sys.platform == "win32":
                print("  .\\.venv\\Scripts\\activate")
            else:
                print("  source .venv/bin/activate")
        except Exception as e:
            print(f"Error creating virtual environment: {e}", file=sys.stderr)
    else:
        print("Virtual environment '.venv' already exists.")

    if not os.path.isdir(".venv"):
        print("No virtual environment found. Creating one...")
        try:
            create(".venv", with_pip=True)
            print("\nVirtual environment '.venv' created successfully.")
            print("To activate it, run:")
            if sys.platform == "win32":
                print("  .\\.venv\\Scripts\\activate")
            else:
                print("  source .venv/bin/activate")
        except Exception as e:
            print(f"Error creating virtual environment: {e}", file=sys.stderr)
    else:
        print("Virtual environment '.venv' already exists.")


# --- NEW: Updated function in commit.py ---
def update_git_log_in_state_file():
    """Fetches the latest git log and injects it into the state file.
    If the git log section doesn't exist, it creates it.
    """
    print("\n--- Updating Git log in state file ---")
    if not os.path.exists(STATE_FILE):
        print(f"Warning: {STATE_FILE} not found. Skipping log update.")
        return

    # 1. Get the latest git log
    log_command = ["git", "log", "-n", "20", '--pretty=format:- %h %s (%cr) <%an>']
    log_result = run_command(log_command)
    git_log = log_result.stdout.strip()

    # 2. Read the state file content
    with open(STATE_FILE, 'r', encoding='utf-8') as f:
        state_content = f.read()

    # 3. Define the pattern and the full section content
    pattern = re.compile(r"(###--- START: GIT_LOG ---###\n)(.*?)(\n?###--- END: GIT_LOG ---###)", re.DOTALL)

    git_log_section_heading = "## Git Commit History"
    full_git_log_section = f"""{git_log_section_heading}

The last 20 commits to the repository.

###--- START: GIT_LOG ---###
{git_log}
###--- END: GIT_LOG ---###
"""

    # 4. Check if the markers exist. If so, replace the content.
    if pattern.search(state_content):
        new_state_content, num_replacements = pattern.subn(f"\\1{git_log}\n\\3", state_content)
        print("Successfully updated git log.")
    # 5. If markers don't exist, add the whole section.
    else:
        print("GIT_LOG section not found. Creating it.")
        # We'll insert it right before the "## Synced Files" section for a clean layout
        synced_files_heading = "## Synced Files"
        if synced_files_heading in state_content:
            new_state_content = state_content.replace(
                synced_files_heading, f"{full_git_log_section}\n{synced_files_heading}"
            )
        else:
            # Fallback in case the heading is missing: just append to the end.
            new_state_content = state_content + "\n" + full_git_log_section

    # 6. Write the updated content back to the file
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        f.write(new_state_content)

# ... (The main() function remains unchanged) ...
def main():
    """Main function to run the setup, update, and commit workflow."""
    setup_environment()

    print("\n--- Starting the update and commit process ---")
    run_command(["python", "update_state.py"], capture=False)
    run_command(["git", "add", "."])

    status_result = run_command(["git", "status", "--porcelain"])
    if not status_result.stdout.strip():
        print("\nNo changes to commit. Exiting.")
        sys.exit(0)

    print("\nPlease select a commit type:")
    for i, commit_type in enumerate(CONVENTIONAL_COMMIT_TYPES):
        description = " ".join(commit_type.split()[1:]).lstrip("# ").strip() if "#" in commit_type else "No description"
        print(f"  {i+1}: {commit_type.split()[0]} ({description})")

    try:
        choice_str = input(f"Enter your choice (1-{len(CONVENTIONAL_COMMIT_TYPES)}): ")
        choice = int(choice_str) - 1
        commit_type = CONVENTIONAL_COMMIT_TYPES[choice].split()[0]
        commit_subject = input(f"Enter commit subject for '{commit_type}': ").strip()

        if not commit_subject:
            print("\nEmpty commit subject. Aborting commit.")
            sys.exit(1)
        full_commit_message = f"{commit_type}: {commit_subject}"
    except (ValueError, IndexError):
        print("\nInvalid choice. Aborting commit.")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user. Exiting.")
        sys.exit(1)

    run_command(["git", "commit", "-m", full_commit_message], check=True)
    update_git_log_in_state_file()
    run_command(["git", "add", STATE_FILE])
    run_command(["git", "commit", "--amend", "--no-edit"])

    print("\nProcess complete!")


if __name__ == "__main__":
    main()
