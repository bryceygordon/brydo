# Brydo Project Roadmap - Complete Specification

## 🎯 Phase 0: Foundation & Testing Infrastructure

### Feature Unit 0.1: Test Suite Refactoring
**Priority:** IMMEDIATE - Required before all other work
**Estimated Effort:** 2-3 hours

#### Objective
Establish a robust, DRY testing infrastructure with centralized fixtures and consistent mocking patterns.

#### Deliverables
1. **Create `tests/conftest.py`** with shared fixtures:
   - `todo_file_factory(tmp_path)` - Creates test todo.txt files with specified content
   - `mocked_today(mocker)` - Provides consistent date mocking (2025-08-22)
   - `sample_tasks()` - Returns common task configurations
   - `sample_todo_content()` - Provides standard todo.txt test content
   - `temp_backup(tmp_path)` - Manages file backups in tests

2. **Refactor ALL existing test files** to use new fixtures:
   - Remove duplicate todo file creation code
   - Replace all date mocking with `mocked_today` fixture
   - Standardize test data using fixtures

3. **Create test utilities module** (`tests/test_utils.py`):
   ```python
   def assert_task_has_attributes(task, **attributes)
   def create_task_with_defaults(**overrides)
   def assert_file_has_section(filepath, section_name, expected_content)
```

#### Implementation Steps

1. Create conftest.py with all fixtures
2. Run tests to ensure no breakage
3. Refactor test files one by one, running tests after each
4. Create test_utils.py
5. Update all assertions to use utilities

#### Success Criteria

- [ ] All tests pass without any direct date mocking in test files
- [ ] No test file creates its own tmp_path todo.txt manually
- [ ] Test execution time reduced by at least 20%
- [ ] Zero duplicate test setup code

---

## 🚀 Phase 7: Advanced Usability & Automation

### Feature Unit 7.1: Ghost Task Management System

**Status:** IN PROGRESS **Estimated Effort:** 4-5 hours

#### Objective

Implement complete ghost task lifecycle: creation, storage, spawning, and management.

#### Technical Specification

##### 7.1.1 GhostCreationProcessor

**File:** `src/otm/processor.py` **Function:** Convert tasks with recurrence rules to ghost tasks

```python
class GhostCreationProcessor:
    """
    Identifies tasks with r: rules in ANY section and moves them to ghosts.
    Handles parent-child relationships for project recurrence.
    """
    
    def process(self, tasks: List[Task]) -> List[Task]:
        """
        1. Find all tasks with recurrence rules (not already ghosts)
        2. Convert task to ghost (task.is_ghost = True)
        3. If task has children, mark them for ghost conversion
        4. Calculate initial spawn date
        5. If spawn date <= today, create spawned instances
        6. Return list of newly spawned tasks
        """
```

##### 7.1.2 Ghost Section Management

**File:** `src/otm/core.py` **Function:** Handle ghosts section in todo.txt

```python
def process_tasks(todo_filepath, backup=False):
    """
    Modified to:
    1. Separate ghost tasks from regular tasks
    2. Write ghosts to ###---ghosts---### section
    3. Write regular tasks to ###---todo---### section
    4. Handle missing sections gracefully
    """
```

##### 7.1.3 Child Task Date Adjustment

**File:** `src/otm/processor.py` **Function:** Adjust child task dates relative to parent spawn

```python
def adjust_child_dates(parent_task, child_task, spawn_date):
    """
    Calculate child due dates relative to parent spawn:
    - If child had due date, calculate offset from original parent date
    - Apply same offset to new spawn date
    - Preserve all other child attributes
    """
```

##### 7.1.4 Multiple Instance Spawning

**Capability:** Handle overdue recurring tasks

- If ghost is overdue by N periods, spawn N instances (max 3 for now)
- Each instance gets sequential due dates
- Children follow parent for each instance

#### Implementation Steps

1. **Create failing tests** (`tests/test_ghost_management.py`):
    
    ```python
    def test_task_with_recurrence_moves_to_ghost()
    def test_ghost_spawns_on_due_date()
    def test_ghost_children_spawn_with_parent()
    def test_child_dates_adjust_relative_to_parent()
    def test_multiple_overdue_instances_spawn()
    def test_ghost_section_created_if_missing()
    ```
    
2. **Implement GhostCreationProcessor**:
    
    - Add to processor.py
    - Insert in pipeline AFTER RecurrenceProcessor
    - Handle parent-child relationships
3. **Update core.py**:
    
    - Modify process_tasks to handle dual sections
    - Implement _write_ghosts_section()
4. **Integration testing**:
    
    - Test with real todo.txt files
    - Verify bd process command works correctly

#### Success Criteria

- [x] Tasks with r: rules automatically move to ghosts section
- [x] Ghost tasks spawn on schedule
- [x] Children maintain relative date relationships
- [x] Multiple overdue instances handled correctly
- [x] All tests pass
- [x] Documentation updated in DOCS.md

---

### Feature Unit 7.2: Intelligent Project Management

**Status:** NOT STARTED **Estimated Effort:** 3-4 hours

#### Objective

Implement cascade completion and project identification system.

#### Technical Specification

##### 7.2.1 Cascade Completion

**File:** `src/otm/processor.py` **New Class:** `CascadeCompletionProcessor`

```python
class CascadeCompletionProcessor:
    """
    When parent marked complete, cascade to all descendants.
    """
    
    def process(self, tasks: List[Task]):
        """
        1. Find newly completed tasks (track state change)
        2. For each completed parent:
           - Recursively mark all children complete
           - Preserve completion timestamp
        3. Add @completed(YYYY-MM-DD) tag
        """
```

##### 7.2.2 Project Virtual Tags

**File:** `src/otm/processor.py` **Update:** `ProjectProcessor`

```python
def process(self, tasks: List[Task]):
    """
    Enhanced to:
    1. Add @@project to any task with children
    2. Add @@child to any task with parent (except constructors)
    3. Maintain tags even after children completed
    """
```

##### 7.2.3 Recursive Project Recurrence

**File:** `src/otm/processor.py` **Update:** `RecurrenceProcessor`

```python
def spawn_project(ghost_project, spawn_date):
    """
    1. Spawn parent task
    2. Recursively spawn all children
    3. Reset completion status on all
    4. Adjust dates relatively
    5. Assign new numbers to family
    """
```

#### Implementation Steps

1. **Create test suite** (`tests/test_project_management.py`)
2. **Implement CascadeCompletionProcessor**
3. **Enhance ProjectProcessor** for new tags
4. **Update RecurrenceProcessor** for recursive spawning
5. **Integration testing** with complex project structures

#### Success Criteria

- [x] Parent completion cascades to all descendants
- [x] @@project and @@child tags properly assigned
- [x] Project ghosts spawn complete structure
- [x] Child dates maintain relative offsets
- [x] No regression in existing functionality

---

### Feature Unit 7.3: Task Segregation & Archiving System

**Status:** COMPLETED **Estimated Effort:** 4-5 hours

#### Objective

Implement automatic organization of completed and deferred tasks.

#### Technical Specification

##### 7.3.1 Archive System

**File:** `src/otm/processor.py` **New Class:** `ArchiveProcessor`

```python
class ArchiveProcessor:
    """
    Moves completed tasks to done.txt during processing.
    """
    
    def __init__(self, archive_path="~/done.txt"):
        self.archive_path = os.path.expanduser(archive_path)
    
    def process(self, tasks: List[Task]) -> List[Task]:
        """
        1. Identify completed tasks (x prefix)
        2. Add @done(YYYY-MM-DD) tag
        3. Append to done.txt (create if needed)
        4. Remove from active tasks list
        5. Return remaining tasks
        """
```

##### 7.3.2 @@no Task Segregation

**File:** `src/otm/processor.py` **New Class:** `NoTaskProcessor`

Python

```
class NoTaskProcessor:
    """
    Segregates @@no tasks to dedicated section.
    """
    
    def process(self, tasks: List[Task]):
        """
        1. Identify @@no tasks
        2. Mark for no section
        3. Delete associated ghost tasks
        4. Maintain task numbers
        """
```

##### 7.3.3 Section Management

**File:** `src/otm/core.py` **Update:** Section handling

Python

```
SECTIONS = ['todo', 'ghosts', 'no', 'constructors', 'tags', 'alias', 'default values']

def ensure_section_exists(filepath, section_name):
    """Create section if missing"""

def write_section(filepath, section_name, lines):
    """Write to specific section"""
```

##### 7.3.4 Ghost Virtual Tag

**File:** `src/otm/parser.py` **Update:** Parser to add @@ghost

Python

```
def _parse_task_list(self, raw_lines, is_ghost):
    """
    Enhanced to:
    - Add @@ghost virtual tag to all ghost section tasks
    - Maintain tag through processing
    """
```

#### Implementation Steps

1. **Test suite** (`tests/test_segregation_archiving.py`)
    
2. **Implement ArchiveProcessor**
    
3. **Implement NoTaskProcessor**
    
4. **Update core.py** for multi-section management
    
5. **Update parser** for @@ghost tag
    
6. **Config integration** for archive path
    

#### Success Criteria

- [x] Completed tasks auto-archive to done.txt
    
- [x] @@no tasks move to dedicated section
    
- [x] Associated ghosts deleted when task marked @@no
    
- [x] All ghost section tasks have @@ghost tag
    
- [x] Archive location configurable
    
- [x] Sections created automatically if missing
    

***

### ⚙️ WORKING_SET.md Update

Here is the new content for your `WORKING_SET.md` file. This sets up our environment for the next feature.

```markdown
## Current Focus: Feature 7.4 - Advanced Display System

### Current Feature:
Rich terminal output with configurable colorization and tag inheritance.

### Active Files:
- tests/test_display_system.py
- src/otm/filter.py
- src/otm/display.py
- src/otm/config.py
- src/otm/composer.py

### Next Steps:
- [x] Create test suite (tests/test_display_system.py)
- [x] Implement TagFilter class for tag inheritance
- [x] Implement ColorizedDisplay class for rich terminal output

---

### Feature Unit 7.4: Advanced Display System

**Status:** NOT STARTED **Estimated Effort:** 5-6 hours

#### Objective

Rich terminal output with configurable colorization and tag inheritance.

#### Technical Specification

##### 7.4.1 Tag Inheritance System

**File:** `src/otm/config.py` **New Section:** Tag hierarchy configuration

```yaml
###---tag-inheritance---###
computer:
  - internet
  - email
  - scripting
  - ai
home:
  - yard
  - kitchen
  - house
###---tag-inheritance end---###
```

**File:** `src/otm/filter.py` (NEW)

```python
class TagFilter:
    """
    Implements tag inheritance for filtering.
    """
    
    def __init__(self, inheritance_config):
        self.build_inheritance_tree(inheritance_config)
    
    def filter_tasks(self, tasks, tag):
        """
        1. Get all child tags of requested tag
        2. Include tasks with tag OR any child tag
        3. Respect @private tag exclusion
        """
```

##### 7.4.2 Color Configuration

**File:** `src/otm/config.py` **New Section:** Color configuration

```yaml
###---colors---###
tags:
  work: red
  home: green
  urgent: bright_red
virtual_tags:
  "@@blocked": grey
  "@@overdue": red
  "@@due": yellow
  "@@upcoming": green
  "@@no": bright_red
  "@@waiting": cyan
  "@@notyet": blue
priorities:
  high: bright_red
  medium: yellow
  low: white
###---colors end---###
```

**File:** `src/otm/display.py` **Update:** Enhanced colorization

```python
class ColorizedDisplay:
    """
    Handles color output with hierarchy.
    """
    
    COLOR_HIERARCHY = [
        '@@no',      # Highest priority
        '@@notyet',
        '@@blocked',
        '@@waiting',
        '@@overdue',
        '@@due',
        '@@upcoming'  # Lowest priority
    ]
    
    def colorize_task(self, task):
        """
        1. Determine highest priority virtual tag
        2. Apply color to entire line
        3. Color individual tags
        4. Color due date based on status
        """
    
    def get_color_for_tag(self, tag, config):
        """Map tag to ANSI color code"""
```

##### 7.4.3 Virtual Tag Exposure

**File:** `src/otm/composer.py` **Update:** Conditional virtual tag writing

```python
def compose_line(self, task, config):
    """
    Enhanced to:
    1. Check expose_virtual_tags in config
    2. If true, append virtual tags at line end
    3. If false, exclude from output (except @@no)
    4. Always show @@no regardless of setting
    """
```

#### Implementation Steps

1. **Test suite** (`tests/test_display_system.py`)
2. **Create TagFilter class**
3. **Update display.py** with ColorizedDisplay
4. **Integrate color config** parsing
5. **Update bd list command** to use new display
6. **Terminal compatibility** testing

#### Success Criteria

- [x] Parent tag filtering includes all children
- [x] @private tag excludes from parent filters
- [x] Colors follow hierarchy (@@no overrides @@overdue)
- [x] Due dates colored by status
- [x] Virtual tags conditionally exposed
- [x] Works in 16-color terminals
- [x] Config fully customizable

---

### Feature Unit 7.5: Query Engine Implementation

**Status:** NOT STARTED  
**Estimated Effort:** 6-8 hours

#### Objective

SQL-like query system with regex support and saved queries.

#### Technical Specification

##### 7.5.1 Query Parser

**File:** `src/otm/query.py` (NEW)

```python
class QueryParser:
    """
    Parses SQL-like query syntax.
    """
    
    OPERATORS = ['AND', 'OR', 'NOT', 'LIKE', 'REGEX', 'IN', '>', '<', '=']
    
    def parse(self, query_string):
        """
        Parse queries like:
        - WHERE tag = 'work' AND priority > 2
        - WHERE description LIKE '%meeting%'
        - WHERE due_date IN ('2025-08-22', '2025-08-23')
        - WHERE description REGEX 'project.*alpha'
        """
        return QueryAST(query_string)
```

##### 7.5.2 Query Executor

**File:** `src/otm/query.py`

```python
class QueryExecutor:
    """
    Executes parsed queries against task list.
    """
    
    def execute(self, query_ast, tasks):
        """
        1. Apply WHERE clause filters
        2. Handle AND/OR/NOT logic
        3. Support date range queries
        4. Fuzzy matching for LIKE
        5. Regex matching
        """
        
    def match_date_range(self, task_date, range_spec):
        """
        Handle:
        - due:2025-08-*
        - due:thisweek
        - due:tomorrow
        - due:overdue
        """
```

##### 7.5.3 Saved Queries

**File:** `src/otm/config.py` **New Section:** Query definitions

```yaml
###---queries---###
urgent_work:
  query: "WHERE tag = 'work' AND (priority > 3 OR due_date <= today)"
  description: "Urgent work items"
  
blocked_projects:
  query: "WHERE virtual_tag = '@@blocked' AND virtual_tag = '@@project'"
  description: "Projects waiting on subtasks"
  
stale:
  query: "WHERE creation_date < today-30 AND NOT completed"
  description: "Tasks older than 30 days"
###---queries end---###
```

##### 7.5.4 CLI Integration

**File:** `src/otm/cli.py` **Update:** Query command

```python
@cli.command()
@click.option('--query', '-q', help='SQL-like query string')
@click.option('--saved', '-s', help='Name of saved query')
def query(query, saved):
    """Execute advanced queries."""
    if saved:
        query = load_saved_query(saved)
    
    parser = QueryParser()
    executor = QueryExecutor()
    
    ast = parser.parse(query)
    results = executor.execute(ast, get_tasks())
    display_tasks(results)
```

#### Implementation Steps

1. **Test suite** (`tests/test_query_engine.py`)
2. **Implement QueryParser** with tokenizer
3. **Build QueryAST** representation
4. **Implement QueryExecutor**
5. **Add saved query support**
6. **CLI integration**
7. **Performance testing** with 1000+ tasks

#### Success Criteria

- [x] SQL-like syntax fully supported
- [x] Regex patterns work correctly
- [x] Date ranges and relative dates work
- [x] Fuzzy matching for text search
- [x] Saved queries load from config
- [x] Performance < 100ms for 1000 tasks
- [x] Clear error messages for invalid queries

---

### Feature Unit 7.6: Error Handling & Recovery

**Status:** NOT STARTED **Estimated Effort:** 3-4 hours

#### Objective

Robust error handling with recovery mechanisms.

#### Technical Specification

##### 7.6.1 Task Validation

**File:** `src/otm/validator.py` (NEW)

```python
class TaskValidator:
    """
    Validates task format and marks invalid tasks.
    """
    
    def validate(self, task_line):
        """
        Check for:
        - Valid date formats
        - Valid priority values
        - Proper tag syntax
        - Recurrence rule validity
        """
        
    def mark_invalid(self, task):
        """
        Add @@invalid tag and error description
        """
```

##### 7.6.2 Strict Mode

**File:** `src/otm/config.py` **New Setting:** Validation mode

```yaml
###---default values---###
strict_mode: false
archive_path: ~/done.txt
expose_virtual_tags: false
postpone: 7d
###---default values end---###
```

##### 7.6.3 Error Recovery

**File:** `src/otm/core.py` **Update:** Error handling

```python
def process_tasks_with_recovery(filepath):
    """
    1. Try processing normally
    2. On error, identify problematic tasks
    3. Mark them @@invalid
    4. Retry processing
    5. Report issues to user
    """
```

#### Implementation Steps

1. **Test suite** (`tests/test_error_handling.py`)
2. **Create TaskValidator**
3. **Implement strict/lenient modes**
4. **Add recovery mechanisms**
5. **User prompting for fixes**

#### Success Criteria

- [x] Invalid tasks marked but don't crash system
- [x] Strict mode enforces validation
- [x] Clear error reporting
- [x] Recovery allows partial processing
- [x] User can easily find/fix invalid tasks

---

## 📋 Phase 8: Performance & Optimization

### Feature Unit 8.1: Performance Optimization

**Status:** NOT STARTED **Estimated Effort:** 2-3 hours

#### Objective

Ensure system handles 1000+ tasks efficiently.

#### Deliverables

1. **Profiling suite** to identify bottlenecks
2. **Optimized parsing** with single-pass algorithm
3. **Lazy loading** for large files
4. **Benchmark tests** for regression prevention

---

## 🎨 Phase 9: Polish & Distribution

### Feature Unit 9.1: Comprehensive Documentation

**Status:** NOT STARTED **Estimated Effort:** 3-4 hours

#### Deliverables

1. **Complete DOCS.md** with all features
2. **Tutorial series** for common workflows
3. **API documentation** for extensions
4. **Video walkthrough** (optional)

---

## 📊 Implementation Order & Dependencies

```mermaid
graph TD
    A[0.1 Test Refactoring] --> B[7.1 Ghost Management]
    B --> C[7.2 Project Management]
    C --> D[7.3 Segregation/Archive]
    D --> E[7.4 Display System]
    E --> F[7.5 Query Engine]
    F --> G[7.6 Error Handling]
    G --> H[8.1 Performance]
    H --> I[9.1 Documentation]
```

## ⚡ Quick Start for New Developers

### Environment Setup

```bash
# Clone repository
git clone <repo>
cd brydo

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -e .
pip install -r requirements-dev.txt

# Run tests
pytest -xvs

# Start development
./ai_sync.py -i
```

### Development Workflow

1. **Select feature unit** from roadmap
2. **Create feature branch**: `git checkout -b feature/7.1-ghost-management`
3. **Write failing tests** first (TDD)
4. **Implement feature** using Python update scripts
5. **Run tests**: `pytest -xvs`
6. **Update documentation** in same commit
7. **Run commit.py** to finalize

### Code Standards

- **PEP 8** compliance required
- **Type hints** for all function signatures
- **Docstrings** for all public methods (Google style)
- **Test coverage** minimum 90%
- **No direct file I/O** outside FileManager class

### Testing Standards

- **Use fixtures** from conftest.py
- **Mock dates** with mocked_today fixture
- **Test isolation** - no test depends on another
- **Clear test names** describing behavior
- **Arrange-Act-Assert** pattern

## 📝 Progress Tracking

### Completed

- ✅ Phase 0-6: Foundation through Installation
- ✅ Tag Parser Refinement
- ✅ Postponing Tasks
- ⚠️ Ghost Task Creation (Partial - needs completion)

### In Progress

- 🔧 Test Suite Refactoring (Priority 1)
- 🔧 Ghost Task Management (Priority 2)

### Upcoming

- 📋 Project Management
- 📋 Segregation/Archiving
- 📋 Display System
- 📋 Query Engine
- 📋 Error Handling
- 📋 Performance
- 📋 Documentation

## 🎯 Success Metrics

Each feature unit is complete when:

1. **All tests pass** (including new tests)
2. **Documentation updated** (DOCS.md and inline)
3. **No regression** in existing features
4. **Code review** complete (if team)
5. **CHANGELOG.md** updated
6. **Commit follows** conventional commits

---

_This roadmap is a living document. Update progress and estimates as work proceeds._
