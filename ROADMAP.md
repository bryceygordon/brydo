# Brydo Project Roadmap

## Phase 0: Project Foundation & Bootstrapping - COMPLETE
- [x] (R.0.1) **Project Structure**
- [x] (R.0.2) **Configuration Management**
- [x] (R.0.3) **initial setup script**
- [x] (R.0.4) **Centralized Logging**
- [x] (R.0.5) **Testing Framework**
- [x] (R.0.6) **File Locking Mechanism**

## Phase 1: The Core Parser & Task Object - COMPLETE
- [x] (R.1.1) **Task Class**
- [x] (R.1.2) **Safe File I/O**
- [x] (R.1.3) **Basic Parsing Logic**

## Phase 2: Attribute & Metadata Parsing - COMPLETE
- [x] (R.2.1) **Task Numbering**
- [x] (R.2.2) **Attribute Parsing**
- [x] (R.2.3) **Sorting Logic**
- [x] (R.2.4) **Testing**

## Phase 3: Status Logic & Projects - COMPLETE
- [x] (R.3.1) **Project Hierarchy**
- [x] (R.3.2) **Virtual Tag Assignment**
- [x] (R.3.3) **Testing**

## Phase 4: The Command-Line Interface (CLI) - COMPLETE
- [x] (R.4.1) **CLI Framework**
- [x] (R.4.2) **Main Process Command**
- [x] (R.4.3) **List/View Command**
- [x] (R.4.4) **Convenience Commands**
- [x] (R.4.5) **Testing**

## Phase 5: Advanced Features & Refinement - IN PROGRESS
- [x] (R.5.1) **Recurrence Logic**
- [x] (R.5.2) **Aliases**
- [ ] (R.5.3) **Constructors (Full Implementation)**
    - [ ] (R.5.3.1) Parse constructor definitions from the `###---constructors---###` section.
    - [ ] (R.5.3.2) Implement named constructor calls (e.g., '$ daily').
    - [ ] (R.5.3.3) Prepend constructor description string to child task descriptions.
- [x] (R.5.4) **Backup Mechanism**
- [x] (R.5.5) **Documentation**
- [x] (R.5.6) **Testing**

## Phase 6: Distribution & Installation - COMPLETE
- [x] (R.6.1) **Packaging**
- [x] (R.6.2) **System-wide Command**
- [x] (R.6.3) **Home Directory Default**

## Phase 6.5: Workflow Automation - COMPLETE
- [x] (R.6.5.1) **Implement Pre-Commit Hooks**
- [x] (R.6.5.2) **Adopt Diff/Patch Workflow**

## Phase 7: Advanced Usability & Automation
- [ ] (R.7.1) **Refine Tag Parser Logic**
    - [ ] (R.7.1.1) Update parser to correctly strip tags from mid-string without removing the preceding space (e.g., 'this is @a test' becomes 'this is a test @a').
- [ ] (R.7.2) **Postponing Tasks & Default Values**
    - [ ] (R.7.2.1) Implement a `PostponeProcessor` to handle `p` prefix and `p:<duration>` attributes.
    - [ ] (R.7.2.2) Parse durations for days, weeks, months, and years (d,w,m,y).
    - [ ] (R.7.2.3) When postponing a task with no due date, set the new due date relative to the current date.
    - [ ] (R.7.2.4) Read and apply `postpone` duration, `priority`, and `tags` from the `###---default values---###` section.
- [ ] (R.7.3) **Automatic Ghost Task Creation**
    - [ ] (R.7.3.1) Implement a `GhostCreationProcessor` to run during `bd process`.
    - [ ] (R.7.3.2) The processor will find regular tasks with `r:` rules, remove them from the `todo` section, and create a corresponding ghost task in the `ghosts` section.
    - [ ] (R.7.3.3) If the recurrence is due today or in the past, it will immediately spawn the first task instance.
- [ ] (R.7.4) **Project Logic Enhancements**
    - [ ] (R.7.4.1) When a parent project is completed, automatically complete all of its uncompleted child tasks.
    - [ ] (R.7.4.2) Add a persistent `@@project` virtual tag to any task that has or has ever had children.
- [ ] (R.7.5) **Recursive Project Recurrence**
    - [ ] (R.7.5.1) Modify `RecurrenceProcessor` to recursively spawn child tasks for projects.
    - [ ] (R.7.5.2) Ensure all spawned subtasks are reset to an uncompleted state while retaining their other original attributes.
- [ ] (R.7.6) **Advanced Display & Tagging**
    - [ ] (R.7.6.1) Implement tag inheritance for filtering in the `bd list` command.
    - [ ] (R.7.6.2) Add a toggle (`expose_virtual_tags: True`) in `default values` to write virtual tags into `todo.txt` during processing.
    - [ ] (R.7.6.3) Colorize individual tag text in `list` output based on `###---tags---###` config.
    - [ ] (R.7.6.4) Colorize the entire task description string based on virtual tag hierarchy (`@@no` > `@@blocked` > etc.).
    - [ ] (R.7.6.5) Colorize the due date string (`d:YYYY-MM-DD`) based on its status.
- [ ] (R.7.7) **Automatic Archiving**
    - [ ] (R.7.7.1) Integrate into the `bd process` command.
    - [ ] (R.7.7.2) Move completed (`x ...`) tasks to a default `~/done.txt` file.
    - [ ] (R.7.7.3) Add a `@done(YYYY-MM-DD)` tag to tasks upon archiving.
    - [ ] (R.7.7.4) Ensure children of completed projects are also archived in the same run.
- [ ] (R.7.8) **Ghost Task Identification**
    - [ ] (R.7.8.1) Automatically assign a `@@ghost` virtual tag to all tasks parsed from the `###---ghosts---###` section.
- [ ] (R.7.9) **Segregate '@@no' Tasks**
    - [ ] (R.7.9.1) During `bd process`, move tasks with the `@@no` virtual tag out of the main `todo` section.
    - [ ] (R.7.9.2) Place them into a new, dedicated `###---no---###` section within `todo.txt`.

## Phase 8: Future Refinements
- [ ] (R.8.1) **Relative Due Dates for Recurring Subtasks**
    - [ ] (R.8.1.1) Design and implement logic to handle due dates on recurring subtasks relative to the parent's new spawn date.

## Phase 9: Advanced Querying
- [ ] (R.9.1) **Boolean Filtering Logic**
    - [ ] (R.9.1.1) Implement an advanced filtering engine for the `list` command supporting boolean logic (`and`, `or`, `not`), property checks (`has:`), and grouping with brackets.
