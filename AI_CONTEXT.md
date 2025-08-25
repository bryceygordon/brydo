# AI_CONTEXT.md - Current Project State
Generated: 2025-08-25 12:42:00

## Current Phase: Feature Unit 8.1 - Performance Optimization

## Current Status: Ready to Begin Performance Work

**Previous Achievement:** Complete test suite repair - all 98 tests passing
**Next Objective:** Implement performance optimization for 1000+ tasks

## Recent Commits:
```
- ff73a6f feat: Feature 7.6 - Error Handling & Recovery fix repair test suite and fix critical bugs in cli, query, and display modules (15 hours ago)
- b2a0617 feat: Feature 7.6 - Error Handling & Recovery (16 hours ago)
- d78e3f6 feat: Query Engine Implementation (16 hours ago)
- d82aebe feat: sql like query parsing (16 hours ago)
- 9432a15 feat: feat(display): implement advanced display system (23 hours ago)
```

## Test Results:
```
============================== 98 passed in 0.22s ==============================
```

## Key Source Files (Recently Fixed):

### src/otm/cli.py
```python
"""
src/otm/cli.py - Key structure and recent fixes
"""

def cli():
    """Brydo Task Manager - Command Line Interface."""

def init(path):
    """Initializes the Brydo environment by creating a todo.txt file."""

def process(filepath, backup, archive_path):
    """Process tasks from todo file."""

def query(query, saved, list_queries, filepath):
    """Execute advanced queries against tasks."""

def list(filepath, tag):
    """List all tasks."""

def add(description, filepath):
    """Add a new task."""

def done(task_number, filepath):
    """Mark a task as completed."""

def validate(fix, strict, filepath):
    """Validate tasks for errors and mark invalid ones."""

def main():
    """Main entry point."""

```

### src/otm/query.py
```python
"""
src/otm/query.py - Key structure and recent fixes
"""

class QueryCondition:
    """Represents a single condition in a WHERE clause."""

class QueryAST:
    """Abstract Syntax Tree representation of a parsed query."""

class AndCondition:
    """Represents an AND condition between two sub-conditions."""

class OrCondition:
    """Represents an OR condition between two sub-conditions."""

class NotCondition:
    """Represents a NOT condition wrapping another condition."""

class QueryParser:
    """
    Parses SQL-like query syntax into an Abstract Syntax Tree.
    
    Supported syntax:
    - WHERE field = 'value'
    - WHERE field > number
    - WHERE field LIKE '%pattern%'
    - WHERE field REGEX 'pattern'
    - WHERE condition AND condition
    - WHERE condition OR condition

    def __init__(self):
        """
        Parse a query string into a QueryAST.
        
        Args:
            query_string: SQL-like query string (e.g., "WHERE tag = 'work'")
            
        Returns:
            QueryAST object representing the parsed query
        """

    def parse(self, query_string: str) -> QueryAST:
        """
        Parse a query string into a QueryAST.
        
        Args:
            query_string: SQL-like query string (e.g., "WHERE tag = 'work'")
            
        Returns:
            QueryAST object representing the parsed query
        """

    def _tokenize(self, query_string: str) -> List[str]:
        """
        Tokenize the query string into individual components.
        
        Handles quoted strings and preserves operators.
        """

    def _parse_condition(self) -> Any:
        """Parse a condition, handling AND/OR precedence."""

    def _parse_primary_condition(self) -> Any:
        """Parse a primary condition (field operator value) or NOT condition."""

class QueryExecutor:
    """
    Executes parsed queries against lists of tasks.
    
    Handles various field types and operators for flexible task filtering.
    """

    def execute(self, query_ast: QueryAST, tasks: List[Task]) -> List[Task]:
        """
        Execute a parsed query against a list of tasks.
        
        Args:
            query_ast: Parsed query structure
            tasks: List of tasks to filter
            
        Returns:
            Filtered list of tasks matching the query
        """

    def _evaluate_condition(self, condition: Any, task: Task) -> bool:
        """Evaluate a condition against a single task."""

    def _evaluate_query_condition(self, condition: QueryCondition, task: Task) -> bool:
        """Evaluate a single field-operator-value condition."""

    def _get_field_value(self, task: Task, field: str) -> Any:
        """Get the value of a field from a task."""

    def _safe_compare(self, a: Any, b: Any, compare_fn) -> bool:
        """Safely compare two values, handling None and type mismatches."""

    def match_date_range(self, task_date: date, range_spec: str) -> bool:
        """
        Handle date range matching for special keywords.
        
        Supports: 'today', 'tomorrow', 'yesterday', 'thisweek', 'overdue', etc.
        """

class SavedQueryManager:
    """
    Manages saved queries from configuration.
    
    Loads query definitions from the ###---queries---### config section
    and provides access by name.
    """

    def __init__(self, queries_config: Dict[str, Dict[str, str]]):
        """
        Initialize with queries configuration.
        
        Args:
            queries_config: Dict mapping query names to their definitions.
                           Each definition should have 'query' and 'description' keys.
        """

    def get_query(self, query_name: str) -> str:
        """
        Get a saved query by name.
        
        Args:
            query_name: Name of the saved query
            
        Returns:
            Query string for the named query
            
        Raises:

    def get_description(self, query_name: str) -> str:
        """
        Get the description for a saved query.
        
        Args:
            query_name: Name of the saved query
            
        Returns:
            Description string for the named query
        """

    def list_queries(self) -> Dict[str, Dict[str, str]]:
        """
        Get a dictionary of all available queries.
        
        Returns:
            Dict of query names to their definitions
        """

    def has_query(self, query_name: str) -> bool:
        """
        Check if a query exists.
        
        Args:
            query_name: Name to check
            
        Returns:
            True if query exists, False otherwise
        """

```

### src/otm/display.py
```python
"""
src/otm/display.py - Key structure and recent fixes
"""

class ColorizedDisplay:
    """Handles color output for tasks based on configuration."""

    def __init__(self, color_config: Dict):

    def _get_color_code(self, color_name: str) -> str:
        """Safely gets a color code from the COLORS map."""

    def colorize_task_line(self, task: Task, line: str) -> str:
        """
        Applies ANSI color codes to a full task line based on a
        defined tag and priority hierarchy.
        """

    def display_tasks(self, tasks: List[Task]):
        """
        Composes and prints a list of tasks to the console, applying colors.
        """

```

### src/otm/config.py
```python
"""
src/otm/config.py - Key structure and recent fixes
"""

class Config:
    """
    Manages the application configuration by parsing the todo.txt file.
    """

    def __init__(self, filepath='todo.txt'):

    def _load_and_parse_file(self):

    def _extract_section(self, content, section_name, is_yaml=False):

```

### src/otm/core.py
```python
"""
src/otm/core.py - Key structure and recent fixes
"""

def _replace_section_in_content(content: str, new_lines: List[str], section: str) -> str:
    """Replace a section within content string (not file)"""

def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:

def _read_and_replace_section_in_memory(file_lines: List[str], new_lines: List[str], section: str) -> List[str]:
    """
    Replace or create a specific section within existing file content in memory.
    Returns the complete file content as a list of lines with newlines.
    """

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None, archive: bool = False) -> List[Task]:

def add_task(todo_filepath: str, description: str):

def complete_task(todo_filepath: str, task_number: int):

def process_tasks(todo_filepath, backup=False, archive_path=None):

```

### src/otm/validator.py
```python
"""
src/otm/validator.py - Key structure and recent fixes
"""

class ValidationError:
    """Represents a validation error with details."""

    def __init__(self, error_type: str, message: str, line_number: Optional[int] = None):

    def __str__(self):

class TaskValidator:
    """
    Validates task format and marks invalid tasks.
    
    Checks for valid date formats, priority values, tag syntax, and recurrence rules.
    Can operate in strict or lenient mode.
    """

    def __init__(self, strict_mode: bool = False):
        """
        Initialize validator.
        
        Args:
            strict_mode: If True, enforces strict validation rules
        """

    def validate_tasks(self, tasks: List[Task]) -> List[Task]:
        """
        Validate a list of tasks and mark invalid ones.
        
        Args:
            tasks: List of tasks to validate
            
        Returns:
            List of tasks with invalid ones marked with @@invalid tag
        """

    def validate_task(self, task: Task, line_number: Optional[int] = None) -> List[ValidationError]:
        """
        Validate a single task and return list of errors.
        
        Args:
            task: Task to validate
            line_number: Optional line number for error reporting
            
        Returns:
            List of ValidationError objects
        """

    def _validate_dates(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate date fields."""

    def _validate_priority(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate priority field."""

    def _validate_tags(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate tag format."""

    def _validate_recurrence(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate recurrence rules."""

    def _validate_description(self, task: Task, line_number: Optional[int]) -> List[ValidationError]:
        """Validate task description."""

    def mark_invalid(self, task: Task, errors: List[ValidationError]) -> Task:
        """
        Mark a task as invalid by adding @@invalid tag and error description.
        
        Args:
            task: Task to mark as invalid
            errors: List of validation errors
            
        Returns:
            Modified task with @@invalid tag and error information
        """

    def has_errors(self) -> bool:
        """Check if any validation errors were found."""

    def get_errors(self) -> List[ValidationError]:
        """Get list of all validation errors."""

    def get_error_summary(self) -> Dict[str, int]:
        """Get summary of error types and counts."""

```

## Project Structure:
```
src/
  __init__.py
  brydo.egg-info/
  otm/
    __init__.py
    composer.py
    display.py
    file_manager.py
    lock.py
    logger.py
    sorter.py
    task.py
    cli.py
    config.py
    parser.py
    processor.py
    core.py
    filter.py
    query.py
    validator.py
    backup/
```

## Next Steps - Performance Optimization (Feature 8.1):

1. **Create Profiling Suite** (`tests/test_performance.py`)
   - Benchmark current parsing performance
   - Identify bottlenecks in task processing pipeline
   - Test with 1000+ task files

2. **Optimize Parsing Pipeline** (`src/otm/parser.py`)
   - Implement single-pass parsing algorithm
   - Reduce regex compilation overhead
   - Cache compiled patterns

3. **Implement Lazy Loading** (`src/otm/core.py`)
   - Load tasks on-demand for large files
   - Implement task streaming for processing

4. **Add Benchmark Tests**
   - Regression prevention for performance
   - CI integration for performance monitoring
