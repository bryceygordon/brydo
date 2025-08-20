# Obsidian Task Manager Roadmap

## Phase 0: Project Foundation & Bootstrapping

The goal of this phase is to establish a robust framework for development, including testing, error handling, and the critical file locking mechanism for safe cloud synchronization.

-   [ ] **Project Structure**: Create the initial directory structure (`src`, `tests`, `docs`).
-   [ ] **Configuration Management**: Implement a class/module to parse `todo.txt` and load settings from all sections (tags, aliases, defaults).
-   [ ] **initial setup script**: this project needs a way to set itself up influding the todo.txt with all the fenced sections pre populated
-   [ ] **Centralized Logging**: Set up a logging module to handle all informational messages and errors, writing to a `todo.log` file.
-   [ ] **Testing Framework**: Configure `pytest` as our testing framework. Create the first test file in the `tests/` directory.
-   [ ] **File Locking Mechanism**:
    -   Implement `acquire_lock()` and `release_lock()` functions that create and delete a `.todo.lock` file.
    -   Integrate this into the main script entry point to ensure only one instance can run at a time.
    -   **Testing**: Write a test to ensure the script exits if a lock file already exists.

## Phase 1: The Core Parser & Task Object

This phase focuses on reading the `todo.txt` file and representing each task as a structured object in memory.

-   [ ] **Task Class**: Create a `Task` class in Python to store all task attributes (description, number, priority, tags, dates, status, indentation level, parent task, etc.).
-   [ ] **Safe File I/O**: Implement the atomic write mechanism (write to temp file, then rename) to prevent data corruption.
-   [ ] **Basic Parsing Logic**:
    -   Develop a parser that reads the `###---todo---###` section line by line.
    -   Identify and parse the simplest task properties:
        -   Completed status (`x `).
        -   Task description.
    -   **Testing**: Write tests to confirm that lines are correctly parsed into `Task` objects with the correct description and completed status.

## Phase 2: Attribute & Metadata Parsing

Enhance the parser to understand the rich metadata embedded in each task line.

-   [ ] **Task Numbering**: Implement logic to find the next available task number and assign it to unnumbered tasks.
-   [ ] **Attribute Parsing**: Use regular expressions to parse and store:
    -   Tags (`@word`).
    -   Priorities (`!` and `p:##`).
    -   Due dates (`d:YYYY-MM-DD`).
    -   Start dates (`s:YYYY-MM-DD`).
-   [ ] **Sorting Logic**: Implement the primary sorting function to order tasks by priority, then due date.
-   [ ] **Testing**: Add specific tests for each attribute parser (e.g., a test that confirms `!!!` results in a priority of 3, a test for parsing `d:2025-12-01`). Test the sorting logic.

## Phase 3: Status Logic & Projects

Implement the context-aware logic for virtual tags and project hierarchies.

-   [ ] **Project Hierarchy**:
    -   The parser must detect indentation to establish parent-child relationships between tasks.
    -   Assign `@@blocked` and `@@blocking` statuses based on these relationships.
-   [ ] **Virtual Tag Assignment**:
    -   Implement logic to assign date-based statuses (`@@due`, `@@overdue`, `@@upcoming`, `@@notyet`).
    -   Implement logic for user-initiated statuses (`w ` -> `@@waiting`, `n ` -> `@@no`).
    -   Enforce the status mutual exclusivity rules.
-   [ ] **Testing**: Write tests for project detection and blocking status assignment. Write tests for each virtual tag scenario (e.g., a task with a past due date should get the `@@overdue` tag).

## Phase 4: The Command-Line Interface (CLI)

Build the user-facing tool to interact with the task file.

-   [ ] **CLI Framework**: Integrate the `rich` and `click` libraries to build the main CLI application.
-   [ ] **Main Process Command**: Create the main command (`otm process`) that runs the full parsing, processing, and file rewrite logic.
-   [ ] **List/View Command**:
    -   Create a `otm list` command that displays tasks.
    -   Implement filtering by tags, priority, and due date.
    -   Implement colored output based on the tag color configuration.
-   [ ] **Convenience Commands**:
    -   `otm add "New task"`
    -   `otm done <task_number>`
-   [ ] **Testing**: Write tests for the CLI commands to ensure they produce the expected output and modify the `todo.txt` file correctly.

## Phase 5: Advanced Features & Refinement

Implement the most complex features from the `todo.txt` specification.

-   [ ] **Recurrence Logic**:
    -   Integrate `python-dateutil` to parse `r:...` rules.
    -   Implement the "ghost task" (`gXX`) logic to spawn new tasks on their due dates.
-   [ ] **Constructors & Aliases**: Implement the parsing and application of `$` constructors and aliases from their respective file sections.
-   [ ] **Backup Mechanism**: Add the function to create the `todo.bak` file.
-   [ ] **Documentation**: Create the `DOCS.md` and `CHANGE_LOG.md` files and populate them.
-   [ ] **Testing**: Write comprehensive tests for recurrence rules, ensuring tasks spawn on the correct dates. Test constructor inheritance.
