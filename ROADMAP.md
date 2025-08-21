# Obsidian Task Manager Roadmap

## Phase 0: Project Foundation & Bootstrapping - COMPLETE
-   [x] **Project Structure**
-   [x] **Configuration Management**
-   [x] **initial setup script**
-   [x] **Centralized Logging**
-   [x] **Testing Framework**
-   [x] **File Locking Mechanism**

## Phase 1: The Core Parser & Task Object - COMPLETE
-   [x] **Task Class**
-   [x] **Safe File I/O**
-   [x] **Basic Parsing Logic**

## Phase 2: Attribute & Metadata Parsing - COMPLETE
-   [x] **Task Numbering**
-   [x] **Attribute Parsing**
-   [x] **Sorting Logic**
-   [x] **Testing**

## Phase 3: Status Logic & Projects - COMPLETE
-   [x] **Project Hierarchy**
-   [x] **Virtual Tag Assignment**
-   [x] **Testing**

## Phase 4: The Command-Line Interface (CLI) - COMPLETE
-   [x] **CLI Framework**
-   [x] **Main Process Command**
-   [x] **List/View Command**
-   [x] **Convenience Commands**
-   [x] **Testing**

## Phase 5: Advanced Features & Refinement - IN PROGRESS
-   [x] **Recurrence Logic**
-   [x] **Aliases**
-   [ ] **Constructors (Full Implementation)**
    -   [ ] Parse constructor definitions from the `###---constructers---###` section.
    -   [ ] Implement named constructor calls (e.g., '$ daily').
    -   [ ] Prepend constructor description to child task descriptions.
-   [x] **Backup Mechanism**
-   [x] **Documentation**
-   [x] **Testing**

## Phase 6: Distribution & Installation - COMPLETE
-   [x] **Packaging**
-   [x] **System-wide Command**
-   [x] **Home Directory Default**

## Phase 7: Advanced Usability Features
-   [ ] **Postponing Tasks & Default Values**
    -   [ ] Implement a `PostponeProcessor` to handle `p` prefix and `p:<duration>` attributes.
    -   [ ] Parse durations for days, weeks, months, and years (d,w,m,y).
    -   [ ] Utilize the `###---default values---###` section for postpone duration, new task priority, and new task tags.
-   [ ] **Recursive Project Recurrence**
    -   [ ] Modify `RecurrenceProcessor` to recursively spawn child tasks for projects.
    -   [ ] Ensure all spawned subtasks are reset to an uncompleted state.
-   [ ] **Advanced Display Coloring**
    -   [ ] Colorize individual tag text in the `list` output based on `###---tags---###` config.
    * [ ] Colorize the entire task description string based on a virtual tag hierarchy (`@@no` > `@@blocked` > `@@notyet` > etc.).
    * [ ] Colorize the due date string (`d:YYYY-MM-DD`) based on its status (overdue, due, upcoming).
-   [ ] **Tag Inheritance for Filtering**
    -   [ ] Implement `list --tag` logic to include child tags from the `tag-inheritence` config.
    -   [ ] Ensure this behavior is for filtering only and does not auto-assign tags.
-   [ ] **Automatic Archiving**
    -   [ ] Integrate into the `bd process` command.
    -   [ ] Move completed (`x ...`) tasks to a default `~/done.txt` file.
    -   [ ] Add a `@done(YYYY-MM-DD)` tag to tasks upon archiving.

## Phase 8: Future Refinements
-   [ ] **Relative Due Dates for Recurring Subtasks**
    -   [ ] Design and implement logic to handle due dates on recurring subtasks relative to the parent's new spawn date.
