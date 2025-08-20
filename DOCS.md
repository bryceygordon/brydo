# Brydo (otm) Documentation

Brydo is a powerful, text-file-based task manager that runs in your terminal. It uses a simple, human-readable `todo.txt` file to manage your tasks, projects, and recurring items.

## Core Philosophy

-   **Text-File First**: Your `todo.txt` is the single source of truth. You can edit it directly at any time.
-   **CLI as an Enhancer**: The `otm` command-line tool is a lens for processing, viewing, and quickly interacting with your tasks.
-   **Automation**: The tool automatically handles task numbering, date stamping, status updates, and recurrence, keeping your list clean and organized.

## Commands

All commands are run via the main `otm.py` script.

### `process`

This is the main command that runs the full processing pipeline on your file.

**Usage:** `python otm.py process [OPTIONS]`

-   It reads all tasks and ghosts.
-   It applies all rules (aliases, constructors, recurrence, numbering, statuses).
-   It sorts the tasks by priority, due date, and creation date.
-   It writes the updated and formatted tasks back to your `todo.txt` file.

**Options:**
-   `--file, -f TEXT`: Specify the path to your todo file (default: `todo.txt`).
-   `--backup`: Creates a `todo.txt.bak` backup before making any changes.

---
### `list`

Displays your tasks in a clean table format without modifying the file.

**Usage:** `python otm.py list [OPTIONS]`

**Options:**
-   `--file, -f TEXT`: Specify the path to your todo file.
-   `--tag TEXT`: Filter the list to show only tasks with a specific tag.

---
### `add`

Quickly adds a new task to your list.

**Usage:** `python otm.py add "DESCRIPTION"`

-   The `DESCRIPTION` is the full text of your task, including any tags (`@tag`) or priorities (`p:5`).

---
### `done`

Marks an existing task as complete.

**Usage:** `python otm.py done TASK_NUMBER`

-   Finds the task with the given `TASK_NUMBER` and marks it as complete (`x `).

---
### `init`

Creates a new, boilerplate `todo.txt` file if one doesn't exist.

**Usage:** `python otm.py init`

-   This is useful for starting a new project or setting up `brydo` for the first time.
