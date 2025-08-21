# Brydo (bd) - A Text-File-Based Task Manager

Brydo is a powerful, text-file-based task manager that runs in your terminal. It uses a simple, human-readable `todo.txt` file to manage your tasks, projects, and recurring items, enhancing it with powerful automation features.

## Core Philosophy

-   **Text-File First**: Your `~/todo.txt` file is the single source of truth.
-   **CLI as an Enhancer**: The `bd` command-line tool processes, views, and interacts with your tasks.
-   **Automation**: The tool automatically handles numbering, status updates, recurrence, and more.

For detailed documentation on syntax and advanced features, please see `DOCS.md`.

## Installation

To install `brydo` and make the `bd` command available system-wide, ensure you have Python and pip installed.

1.  **Clone the repository:**
    ```sh
    git clone <your-repo-url>
    cd brydo
    ```

2.  **Install the package:**
    From the root of the project directory, run the pip install command. This will handle all dependencies and set up the `bd` command.
    ```sh
    pip install .
    ```

## Basic Usage

Once installed, you can use the `bd` command from any directory. It will automatically find and process your `~/todo.txt` file.

-   **Process your file:** (Apply all rules, sort, and update)
    ```sh
    bd process
    ```

-   **List all tasks:**
    ```sh
    bd list
    ```

-   **Add a new task:**
    ```sh
    bd add "My new task @work"
    ```

-   **Complete a task:**
    ```sh
    bd done 3
    ```
