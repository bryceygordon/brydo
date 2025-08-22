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
### [0.4.0] - 2025-08-22

#### Added
-   **Postpone Feature**:
    -   Tasks can now be postponed using a `p ` prefix for a default duration or `p:<duration>` for a specific duration (e.g., `p:3d`, `p:2w`).
    -   The `###---default values---###` section is now active and can be used to set a default `postpone` duration.
    -   The `Parser` is updated to recognize postpone rules, and a new `PostponeProcessor` handles the date logic.
