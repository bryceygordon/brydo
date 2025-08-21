# Brydo (bd) Documentation

Brydo is a powerful, text-file-based task manager that runs in your terminal. It uses a simple, human-readable `todo.txt` file to manage your tasks, projects, and recurring items.

## Core Philosophy

-   **Text-File First**: Your `~/todo.txt` file is the single source of truth.
-   **CLI as an Enhancer**: The `bd` command-line tool processes, views, and interacts with your tasks.
-   **Automation**: The tool automatically handles numbering, status updates, recurrence, and more.

## Commands

All commands are run using the `bd` executable.

### `process`

This is the main command that runs the full processing pipeline on your file.

**Usage:** `bd process [OPTIONS]`

-   It reads all tasks and ghosts from `~/todo.txt`.
-   It applies all rules (aliases, constructors, recurrence, numbering, statuses).
-   It sorts the tasks by priority, due date, and creation date.
-   It writes the updated and formatted tasks back to your file.

**Options:**
-   `--file, -f TEXT`: Specify a different path to your todo file.
-   `--backup`: Creates a `todo.txt.bak` backup before making any changes.

---
### `list`

Displays your tasks in a clean table format without modifying the file.

**Usage:** `bd list [OPTIONS]`

**Options:**
-   `--file, -f TEXT`: Specify a different path to your todo file.
-   `--tag TEXT`: Filter the list to show only tasks with a specific tag.

---
### `add`

Quickly adds a new task to your list.

**Usage:** `bd add "DESCRIPTION"`

-   The `DESCRIPTION` is the full text of your task, including any tags (`@tag`) or priorities (`p:5`).

---
### `done`

Marks an existing task as complete.

**Usage:** `bd done TASK_NUMBER`

-   Finds the task with the given `TASK_NUMBER` in your file and marks it as complete (`x `).

---
### `init`

Creates a new, boilerplate `todo.txt` file.

**Usage:** `bd init`

-   This command will create the file at `~/todo.txt` by default.

---
### Constructors

Constructors are a powerful feature for applying a set of attributes to a group of nested tasks. They are defined by lines starting with `$`.

#### Inline Constructors
You can define a constructor "inline" to apply rules to its direct children.

$ Project Alpha r:freq=weekly @urgent
- Plan the first phase
- Draft the memo

In the example above, both sub-tasks will automatically inherit the `r:freq=weekly` rule and the `@urgent` tag.

#### Named Constructors
For rules you reuse often, you can define them in the `###---constructors---###` section of your `todo.txt` and then call them by name.

```yaml
###---constructors---###
daily:
  str: "Daily Standup:"
  freq: "daily"
  tags: "@meeting"
###---constructors end---###

You can then apply these rules like so:

$ daily
    - Review yesterday's progress

The sub-task will be processed to become "Daily Standup: Review yesterday's progress" and will inherit the r:freq=daily rule and the @meeting tag.


---
#### **File to Update: `CHANGE_LOG.md`**
```markdown
# Change Log

All notable changes to this project will be documented in this file.

---
### [0.1.0] - 2025-08-20

#### Added
-   **Core Engine**: Full pipeline for parsing, processing, sorting, composing, and writing tasks from a `todo.txt` file.
-   **Task Model**: Tasks are represented as structured objects with attributes for priority, dates, tags, and project hierarchy.
-   **Processors**:
    -   `NumberingProcessor`: Assigns and recycles the lowest available numbers to new tasks.
    -   `ProjectProcessor`: Establishes parent-child relationships and applies `@@blocked`/`@@blocking` statuses.
    -   `StatusProcessor`: Assigns date-based (`@@due`, `@@overdue`) and prefix-based (`@@waiting`, `@@no`) virtual tags.
    -   `RecurrenceProcessor`: Handles `r:key=value` rules for ghost tasks, automatically calculating the next occurrence and spawning new tasks.
    -   `AliasProcessor`: Expands recurrence aliases.
-   **CLI (`click`)**:
    -   `process`: Runs the full processing pipeline. Supports `--backup` flag.
    -   `list`: Displays tasks in a `rich` table. Supports `--tag` filtering.
    -   `add`: Adds a new task.
    -   `done`: Marks a task as complete by its number.
    -   `init`: Creates a boilerplate `todo.txt` file.
-   **Safe Operations**:
    -   Uses a `.todo.lock` file to prevent concurrent runs.
    -   Uses atomic writes to prevent data corruption.
-   **Testing (`pytest`)**: Comprehensive test suite covering all core logic, processors, and CLI commands.

#### Fixed
-   Resolved a persistent `TypeError` related to mocking the C-implemented `datetime.date` object by applying a robust patching pattern consistently across the test suite.
-   Corrected numerous logical errors in tests and the core application revealed by the TDD process.

### [0.2.0] - 2025-08-21

#### Added
-   **System-Wide Installation**: The project is now a proper installable Python package via `pip install .`.
-   **`bd` Command**: After installation, the script can be invoked system-wide with the `bd` command.
-   **Home Directory Default**: The default `todo.txt` file location is now `~/todo.txt`, allowing the `bd` command to work from any directory.
-   `python-dateutil` is now a dependency for robust recurrence parsing.

#### Changed
-   The main entry point is now `otm.py` in the project root, aligned with packaging standards.
-   All CLI commands in `otm.py` and core functions in `src/core.py` now default to using `~/todo.txt`.
-   `DOCS.md` updated to reflect new installation and usage instructions.

#### Removed
-   `requirements.txt` has been removed in favor of defining dependencies directly in `pyproject.toml`.

### [0.3.0] - 2025-08-21

#### Added
-   **Full Constructor Implementation**:
    -   The `ConstructorProcessor` now handles both inline constructors (e.g., `$ Project @tag`) and named constructors (e.g., `$ daily`).
    -   Named constructors can be defined in a `###---constructors---###` YAML block.
    -   Constructors can now prepend a string (`str:`) to the beginning of all child task descriptions.
