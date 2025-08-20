
### `META_PROMPT.md`
###--- START: META_PROMPT.md ---###

# Project State Document

## Meta-Note: The Project Charter**
>
> **!!!WARNING - AI ASSISTANT WILL ALWAYS READ THIS FULL CHARTER AND HOLD IT IN ITS MIND WITH THE HEAVIEST OF WEIGHT!!!**
>
> This document is the single source of truth for the Obsidian Task Manager project. Its purpose is to maintain a complete and up-to-date reflection of the project's state.
>
> **Core Principles:**
> 1.  **Completeness of Code & Roadmap:** This file must always contain the complete, unabridged code and roadmap. No detail is to be omitted or summarized. Updates to the roadmap will be provided as "patch" instructions.
> 2.  **Documentation:** All functions, classes, and methods must have clear, informative docstrings.
> 3.  **Robustness:** The application must incorporate comprehensive error handling and a centralized logging system.
> 4.  **Living Document:** The vision and setup instructions must be kept current.
>
> **Development Workflow:**
> 5.  **Source First:** All code changes will be made directly to the source code files (`.py`, `.yaml`, `.md` etc.).
> 6.  **Patch Style:** The AI assistant will provide code changes as full, corrected functions/classes with instructions to "replace" the corresponding file.
> 7.  **Quality Check & Commit (The Chore):** After each significant feature or fix, the test suite must be run (`./run_tests.sh`). If all tests pass, the `./commit.py` script must be run to sync the `PROJECT_STATE.md` and commit all changes to Git.
> 8. **Testing & Testing evolution:** For every new feature, we add a new test. For every bug we fix, we first write a test that fails because of the bug, and then confirm the test passes after the fix is applied.
> **Code Quality & Conventions:**
> 9.  **Code Style:** All Python code will adhere to the PEP 8 style guide to ensure consistency and readability.
> 10.  **Commit Messages:** All Git commits will follow the "Conventional Commits" specification (e.g., `feat:`, `fix:`, `docs:`, `style:`, `refactor:`, `test:`, `chore:`). Where AI anticipates a commit it will provide the appropriate specification and message.
> 11. **AI commit awareness:** AI will read the latest commits and ensure they are happy with what has been done before proceeding.
> 12.  **Self Policing AI:** AI will  police its own work being sure to test it against this charter. before posting the end result. If it does not pass the charter it is illegal. If the AI feels it needs to deviate it will ask for permission before it does. AI will pay extremely close attention to ensuring existing functionality is not accidentally omitted in patching.
>
>**Design Philosophy:**
> Modular Plug-and-Play Architecture
>_The system will be built as a **plugin framework**. The core is minimal and never rewritten. All features live in **plugins**_.
>**Core Responsibilities:**
>   * Define **interfaces** (abstract base classes or protocols) that every plugin must follow.
>   * Provide a **loader** that dynamically imports all plugins from the `plugins/` folder using `importlib`.
>   * Parse a **config file (YAML/JSON)** that dictates which plugins run and in what order.
>**Plugin Responsibilities:**
>   * Each plugin is a single file or package that implements one class/function following the core interface.
>   * Plugins are **isolated**: no cross-dependencies, no touching core.
>   * Each plugin has **dedicated unit tests**.
>**Workflow:**
>   1. To add or change functionality, drop a new plugin file into `plugins/`.
>   2. Update config if order/selection matters.
>   3. Core auto-loads the plugin at runtime—no edits to existing code.
>**Changelog & Documentation:**
>Documentation will be kept current with every patch. If functionality is added it will be added to the `DOCS.md` file. If functionality is removed it will be removed from the documentation. AI assistant will not remove functionality without express permission from me. All changes will be documented in detail in `CHANGE_LOG.md.` Updates to `CHANGE_LOG.md` will not be patch based but rather, every change will be appended to the ongoing list. AI assistant is to present this to me in a "append this to the end of `CHANGE_LOG.md`" style. `CHANGE_LOG.md` is the only file that is to be updated in this manner, all the rest will be in a replace this file type manner.

###--- END: META_PROMPT.md ---###
---

### `ROADMAP.md`
###--- START: ROADMAP.md ---###

# Obsidian Task Manager Roadmap

## Phase 0: Project Foundation & Bootstrapping

The goal of this phase is to establish a robust framework for development, including testing, error handling, and the critical file locking mechanism for safe cloud synchronization.

-   [ ] **Project Structure**: Create the initial directory structure (`src`, `tests`, `docs`).
-   [ ] **Configuration Management**: Implement a class/module to parse `todo.txt` and load settings from all sections (tags, aliases, defaults).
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

###--- END: ROADMAP.md ---###
---


## Git Commit History

The last 20 commits to the repository.

###--- START: GIT_LOG ---###
- 34bf912 feat: (task): create Task class to represent a to-do item (0 seconds ago) <Bryce>
- 55909f2 feat: (core): implement testing framework and file lock (3 minutes ago) <Bryce>
- 0f79367 feat: setup core application structure and configuration (9 minutes ago) <Bryce>
- 39408aa chore: updated meta prompt (15 minutes ago) <Bryce>
- b704ecc chore: updated roadmap (22 minutes ago) <Bryce>
- eb0bdea chore: inject roadmap (29 minutes ago) <Bryce>
- 3f199b6 chore: write and implement roadmap (29 minutes ago) <Bryce>
- d868e08 chore: inject meta prompt (39 minutes ago) <Bryce>
- e65e2b5 chore: add meta promp .md (41 minutes ago) <Bryce>
- e14d016 chore: setup git and basic folder structure (42 minutes ago) <Bryce>

###--- END: GIT_LOG ---###
---
### `tests/test_task.py`
###--- START: tests/test_task.py ---###

###--- END: tests/test_task.py ---###

---
### `src/task.py`
###--- START: src/task.py ---###

###--- END: src/task.py ---###

---
### `tests/test_lock.py`
###--- START: tests/test_lock.py ---###

###--- END: tests/test_lock.py ---###

---
### `tests/test_config.py`
###--- START: tests/test_config.py ---###

###--- END: tests/test_config.py ---###

---
### `src/lock.py`
###--- START: src/lock.py ---###

###--- END: src/lock.py ---###

---
### `pyproject.toml`
###--- START: pyproject.toml ---###

###--- END: pyproject.toml ---###
---

### `todo.log`
###--- START: todo.log ---###

###--- END: todo.log ---###

---
### `src/logger.py`
###--- START: src/logger.py ---###

###--- END: src/logger.py ---###

---
### `src/config.py`
###--- START: src/config.py ---###

###--- END: src/config.py ---###
---
### `requirements.txt`
###--- START: requirements.txt ---###

###--- END: requirements.txt ---###
---
### `otm.py`
###--- START: otm.py ---###

###--- END: otm.py ---###
---
### `todo.txt`
###--- START: todo.txt ---###

###---todo.txt---###

# philosophy:
#   this is not a calendar. it is a todolist. for specific times and scheduling behaviour look to a calendar
#

# this is the basis upon which the main script iterates and performs all its actions

# the script will look for the below fences to deliniate specific areas of the todo list.
###---todo---###
this is a task #<--each new line is a new task
this is a task too #<--you see this is a new line and so it is a new task
x this is a completed task and I will be moved #<-- lines starting with x (and space) are completed
# completed tasks are moved to the done.txt upon script scanning
1 this task has been identified and numbered and now have a status of pending#<-- the script has picked this up on a run through and assigned it a task number of 1
# tasks have a status property. some properties are inferred like the pending property above. @@pending is the explicit virtual tag for this tatus.
tasks without numbers haven't been processed yet but are stil tasks
tasks can have @tags #<-- this task is tagged with the tags tagged
you can use @tags in the middle of @task and they will be processed #<-- this tag has been processed below and would be replaced by the below line
2 you can use tags in the middle of a task and they wil be processed @tags @task #<-- if the above line was processed it would change into this line (@ symbols removed and tags appended to the end)
if @tags are on the end of a task they are @removed #<-- this tag has been processed below and would be replaced by the below line
3 if tags are on the end of a task they are @tags @removed #<-- tags that are the last word of a task are removed from the task and appended to the end of the task
# Projects are tasks with nested tags. when they are picked up by the script they have an appropriate numbering convention as seen below. subtasks block their parent project and their parent project is blocked but its subtasks.
#   their blocked or blocking state is stored as the appropriate blocked or blocking status.
4 this is a project and I depend on my subtasks and I have a status of blocked #<-- blocked by 4.1, 4.2 and 4.3 explicit virtual tag is @@blocked
    4.1 tasks with nested tasks are always projects #<-- has a status of blocking and is blocking 4.1
    4.2 this task and the task above are called subtasks #<-- has a status of blocking and is blocking 4.1 explicit virtual tag is @@blocking
    4.3 I am also dependant on my subtasks I have a status of bocked #<-- blocked by 4.3.1, 4.3.2 and 4.3.3
        4.3.1 the above task is also considdered a project
        4.3.2 this task and the task above are subtasks of
        4.3.3 complete all of us 3 4.3.3 4.3.2 4.3.1 before completing our parent project
x 5 here is another completed task considder me moved to done I have made room number 5
5 task numbers are recycled as they become available #<-- note how this new task has been given the number of 5 as it is now available since the previous task with 5 has been completed
6 projects are identified are automatically identified by the script when they see the indentation
    6.1 I have caused the script to recognise that 6 is a project
w 7 the user has placed a w at the start indicating they are waiting on something else to happen before this can be completed  #<-- this task will be changed into the task below upon script scan
7 the user has placed a w at the start indicating they are waiting on something else to happen before this can be completed @@waiting #<--this `@@` is a virtual tag, the script has removed the w and appended the @@waiting status tag
# some virtual tags are mutually exclusive. i will list them now and tell you how they interact. @@no means not doing and overrides all other virtual status. @@blocked similarly overides. @@notyet sits below blocked and @@blocking, @@waiting and @@pending sit in the same group and can be used together.
this is an unprocessed task that that the user has explicitly stated its virtual tags @@no @@waiting #<-- note that this task when processed will have both statuses but only the @@no will be active. if @@no is removed @@waiting will be invoked.
8 tasks can have any number of priority levels and I have a priority of none
9 I have a priority of 1 ! #<--- the `!` symbol delineates priority
10 I have a priority of 2 !!
11 I have a 3 !!! priority #<-- priorities don't have to be at the end
11 I have no priority! #<-- there was no space before the `!` and so no priority was given
12 I have a priority of 4 !!!!
I have a priority of 27 !!!!!!!!!!!!!!!!!!!!!!!!!!!
I also have a priority of 27 p:27 <--priorities can also take this form
n 13 this is a task i have decided not to do #<-- this line will be replaced with the line below on scan
13 this is a task i have decided not to do @@no #<-- the scan has assigned the @@no virtual tag
# there is a sorting function that asks if i want to archive or delete @@no tasks, and if i say they are to be archived or deleted they will be either be completed deteted or moved to the archive.txt and their numbers become available
I am a task and i have a due date thats upcomming d:2025-08-27 #<--the script is intillegent enought to know that the letter I is allowed to be used with a space next to it at the start of a task line
14 I am a task and i have a due date upcomming d:2025-08-27 @@upcoming <--scanned by the script and because the date was before the due date it was assigned a virtual tag of @@upcoming
I am a task and i have a due date thats due d:2025-08-27
15 I am a task and i have a due date thats due d:2025-08-20 @@due #<--scanned by the script and because the due date is today it is assigned @@due
I am a task and i have a due date thats overdue d:2025-07-21
16 I am a task and i have a due date thats overdue d:2025-07-21 @@overdue <--scanned by the script and because the due date is not today and is in the past it is assigned @@overdue
I will recur every 7 days d:2025-08-20 r:freq=weekly;by=thursday #<--supports a wide range of recurrance types including but not limited too weekdays,fortnightly, monthly,every monday, every tuesday etc.
g17 I will recur every 7 days d:2025-08-20 r:freq=weekly;by=thursday #<--note g17 delineates a ghost task. this is an internal task spawning tasks on the appropriate date. more on this in the comment below.
# a ghost task owns the number it is assinged. no other task can use this number except tasks it spawns. a ghost task checks at run time if the due date is today and if it is it will spawn a new task with the same name for completing. the new task will have the task number of the ghost task, in this occasion it is 17. if there is an existing task with 17 (which is a spawned task) it will be overidden by the new one
$ name:daily this is is a property constructer r:freq=daily @cool-functionality #<-- lines starting with $ create a set of rules for all nested tasks to inherit
    this task will get daily recurrenc and cool-functionaliy tag
    this task will also get those tags <--this and the task above will inherit the properties of the constructor including the text string.
18 this is is a property constructer this task will get daily recurrenc and cool-functionaliy tag r:freq=daily @cool-functionality
19 this is is a property constructer this task will also get those tags r:freq=daily @cool-functionality #<-- this and the task above have inherited the properties of the `daily` constructor as well as being prepended by the task string.
$ daily #<-- once constructors have been defined they can be called by name
    this task will also inherit the daily properties
20 this is is a property constructer this task will also inherit the daily properties r:freq=daily @cool-funtionality
27 tasks will often not be in numerical order #<-- jumped from 20 to 27
22 as sometimes tasks are finished and so they leave numerical gaps
21 projects can recur too r:freq=fortnightly;by=thursday
    21.1 this subtask will respawn with parent project from the ghost task with the same frequency
this task is using a recurrence alisa r:fortnightly
23 tasks can have start dates s:2025-10-10 #<-- handy to not list if you cannot start and get the @@notyet attribute
p 24 this task has been postponed until later d:2025-08-25 #<-- user has inputted a p to postpone this task by a defined amount
24 this task has been postponed until later d:2025-09-09 #<-- 15 days was added to this date as the defualt value from the defaults set the the default values section
p:1w 25 this task has been postponed 1 week d:2025-08-25 #<-- user can specify the postpone period
###---todo end---###
# the tags section is in yaml
#   this section will let you specify colours for each tag that will be displayed in terminal if the sscript prints them to terminal.
###---tags---###
tags:
@tags
- colour:red
@task
- coulor:blue
@removed
- colour:black
virtual-tags:
@@upcomming
- colour:green
@@no
    - colour:bright-red
@@waiting
- colour:orange
@@due
- colour:green
@@overdue
- colour:red
@@blocked
- colour:grey
# tags can inherit other tags.
tag-inheritence:
# if this list is filtered by @computer it will automatically list @python, @terminal, @email
# if i use computer as a tag however it will not automatially assign the other tags.
@computer
- @python
- @terminal
- @email
@home
- @yard
- @kitchen
- @house
###---tags end---###
###---alias---###
# this is the alia section where you can setup your own alias for different things
aliases:
# overrides
- fortnightly:"freq=weekly;interval=2"   # user overrides built-in
- thursday:"freq=weekly;by=thursday"     # explicit user rule

# new custom aliases
- 1st-monday:"freq=monthly;by=1st-monday"
- last-friday:"freq=monthly;by=last-friday"
- payday:"freq=monthly;by=last-friday"
###---alias end---###
###---constructers---###
# constructers that have been parsed are removed from their todo location and stored here for future use
daily
- str:"this is is a property constructer"
- freq:daily
- tags:@cool-functionality
###---contsructers end---###
###---default values---###
- postpone:15d
###---default values end---###
###---todo.txt end---###

###--- END: todo.txt ---###
---
