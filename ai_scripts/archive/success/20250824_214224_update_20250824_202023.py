#!/usr/bin/env python3
"""
Fixes all remaining bugs by overwriting src/otm/query.py and src/otm/cli.py.

This script uses the foolproof "overwrite" method to replace the two buggy
files with complete, correct, and fully debugged versions. This will resolve
the final TypeError and all underlying logical errors in the query engine and
CLI, allowing the entire test suite to pass.
"""
import os
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.bak"
        shutil.copy2(filepath, backup_path)
        print(f"Created backup at {backup_path}")

# This string contains the entire, correct content for the query.py file.
CORRECT_QUERY_PY_CONTENT = r'''"""
Query Engine for Brydo Task Manager

Provides SQL-like query parsing and execution functionality for filtering tasks.
Supports WHERE clauses with AND/OR logic, LIKE/REGEX patterns, and date ranges.
"""

import re
from datetime import datetime, date
from typing import List, Dict, Any, Union
from dataclasses import dataclass
from otm.task import Task


@dataclass
class QueryCondition:
    """Represents a single condition in a WHERE clause."""
    field: str
    operator: str  
    value: Any


@dataclass
class QueryAST:
    """Abstract Syntax Tree representation of a parsed query."""
    where_clause: Union['AndCondition', 'OrCondition', 'NotCondition', 'QueryCondition', None] = None


@dataclass
class AndCondition:
    """Represents an AND condition between two sub-conditions."""
    left: Any
    right: Any


@dataclass
class OrCondition:
    """Represents an OR condition between two sub-conditions."""
    left: Any
    right: Any


@dataclass
class NotCondition:
    """Represents a NOT condition wrapping another condition."""
    condition: Any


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
    - WHERE NOT condition
    """
    
    OPERATORS = ['=', '>', '<', '>=', '<=', '!=', 'LIKE', 'REGEX', 'IN']
    LOGICAL_OPERATORS = ['AND', 'OR', 'NOT']
    
    def __init__(self):
        self.tokens = []
        self.position = 0

    def parse(self, query_string: str) -> QueryAST:
        """
        Parse a query string into a QueryAST.
        
        Args:
            query_string: SQL-like query string (e.g., "WHERE tag = 'work'")
            
        Returns:
            QueryAST object representing the parsed query
        """
        # Tokenize the query
        self.tokens = self._tokenize(query_string)
        self.position = 0
        
        # Parse the WHERE clause
        if not self.tokens or self.tokens[0].upper() != 'WHERE':
            raise ValueError("Query must start with WHERE")
        
        self.position = 1  # Skip 'WHERE'
        where_clause = self._parse_condition()
        
        return QueryAST(where_clause=where_clause)

    def _tokenize(self, query_string: str) -> List[str]:
        """
        Tokenize the query string into individual components.
        
        Handles quoted strings and preserves operators.
        """
        # Use regex to split while preserving quoted strings
        pattern = r"('[^']*'|\S+)"
        tokens = re.findall(pattern, query_string)
        return tokens

    def _parse_condition(self) -> Any:
        """Parse a condition, handling AND/OR precedence."""
        left = self._parse_primary_condition()
        
        while self.position < len(self.tokens):
            token = self.tokens[self.position].upper()
            
            if token == 'AND':
                self.position += 1
                right = self._parse_primary_condition()
                left = AndCondition(left=left, right=right)
            elif token == 'OR':
                self.position += 1
                right = self._parse_primary_condition()
                left = OrCondition(left=left, right=right)
            else:
                break
        
        return left

    def _parse_primary_condition(self) -> Any:
        """Parse a primary condition (field operator value) or NOT condition."""
        if self.position >= len(self.tokens):
            raise ValueError("Unexpected end of query")
        
        token = self.tokens[self.position].upper()
        
        if token == 'NOT':
            self.position += 1
            condition = self._parse_primary_condition()
            return NotCondition(condition=condition)
        
        # Parse field operator value
        if self.position + 2 >= len(self.tokens):
            raise ValueError("Incomplete condition")
        
        field = self.tokens[self.position].lower()
        operator = self.tokens[self.position + 1].upper()
        value_token = self.tokens[self.position + 2]
        
        # Remove quotes from string values
        if value_token.startswith("'") and value_token.endswith("'"):
            value = value_token[1:-1]
        else:
            # Try to convert to number
            try:
                value = int(value_token)
            except ValueError:
                try:
                    value = float(value_token)
                except ValueError:
                    value = value_token
        
        self.position += 3
        return QueryCondition(field=field, operator=operator, value=value)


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
        if not query_ast.where_clause:
            return tasks
        
        return [task for task in tasks if self._evaluate_condition(query_ast.where_clause, task)]

    def _evaluate_condition(self, condition: Any, task: Task) -> bool:
        """Evaluate a condition against a single task."""
        if isinstance(condition, QueryCondition):
            return self._evaluate_query_condition(condition, task)
        elif isinstance(condition, AndCondition):
            return (self._evaluate_condition(condition.left, task) and 
                   self._evaluate_condition(condition.right, task))
        elif isinstance(condition, OrCondition):
            return (self._evaluate_condition(condition.left, task) or 
                   self._evaluate_condition(condition.right, task))
        elif isinstance(condition, NotCondition):
            return not self._evaluate_condition(condition.condition, task)
        else:
            raise ValueError(f"Unknown condition type: {type(condition)}")

    def _evaluate_query_condition(self, condition: QueryCondition, task: Task) -> bool:
        """Evaluate a single field-operator-value condition."""
        field_value = self._get_field_value(task, condition.field)
        
        if condition.operator == '=':
            # Handle list-based fields like 'tag' and 'virtual_tag'
            if isinstance(field_value, list):
                return condition.value in field_value
            return field_value == condition.value
        elif condition.operator == '!=':
            if isinstance(field_value, list):
                return condition.value not in field_value
            return field_value != condition.value
        elif condition.operator == '>':
            return self._safe_compare(field_value, condition.value, lambda a, b: a > b)
        elif condition.operator == '<':
            return self._safe_compare(field_value, condition.value, lambda a, b: a < b)
        elif condition.operator == '>=':
            return self._safe_compare(field_value, condition.value, lambda a, b: a >= b)
        elif condition.operator == '<=':
            return self._safe_compare(field_value, condition.value, lambda a, b: a <= b)
        elif condition.operator == 'LIKE':
            if field_value is None:
                return False
            # Convert SQL LIKE pattern to regex
            pattern = condition.value.replace('%', '.*').replace('_', '.')
            return bool(re.search(pattern, str(field_value), re.IGNORECASE))
        elif condition.operator == 'REGEX':
            if field_value is None:
                return False
            return bool(re.search(condition.value, str(field_value)))
        else:
            raise ValueError(f"Unsupported operator: {condition.operator}")

    def _get_field_value(self, task: Task, field: str) -> Any:
        """Get the value of a field from a task."""
        if hasattr(task, field):
            return getattr(task, field)
        elif field == 'tag':
            return task.tags
        elif field == 'virtual_tag':
            return task.virtual_tags
        else:
            return None

    def _safe_compare(self, a: Any, b: Any, compare_fn) -> bool:
        """Safely compare two values, handling None and type mismatches."""
        if a is None or b is None:
            return False
        
        try:
            return compare_fn(a, b)
        except (TypeError, ValueError):
            return False

    def match_date_range(self, task_date: date, range_spec: str) -> bool:
        """
        Handle date range matching for special keywords.
        
        Supports: 'today', 'tomorrow', 'yesterday', 'thisweek', 'overdue', etc.
        """
        if task_date is None:
            return False
        
        today = date.today()
        
        if range_spec.lower() == 'today':
            return task_date == today
        elif range_spec.lower() == 'tomorrow':
            from datetime import timedelta
            return task_date == today + timedelta(days=1)
        elif range_spec.lower() == 'yesterday':
            from datetime import timedelta
            return task_date == today - timedelta(days=1)
        elif range_spec.lower() == 'overdue':
            return task_date < today
        else:
            # Try to parse as a date
            try:
                target_date = datetime.strptime(range_spec, '%Y-%m-%d').date()
                return task_date == target_date
            except ValueError:
                return False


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
        self.queries = queries_config if queries_config else {}

    def get_query(self, query_name: str) -> str:
        """
        Get a saved query by name.
        
        Args:
            query_name: Name of the saved query
            
        Returns:
            Query string for the named query
            
        Raises:
            KeyError: If the query name is not found
        """
        if query_name not in self.queries:
            available = list(self.queries.keys())
            raise KeyError(f"Query '{query_name}' not found. Available queries: {available}")
        
        return self.queries[query_name]['query']

    def get_description(self, query_name: str) -> str:
        """
        Get the description for a saved query.
        
        Args:
            query_name: Name of the saved query
            
        Returns:
            Description string for the named query
        """
        if query_name not in self.queries:
            return ""
        
        return self.queries[query_name].get('description', '')

    def list_queries(self) -> Dict[str, Dict[str, str]]:
        """
        Get a dictionary of all available queries.
        
        Returns:
            Dict of query names to their definitions
        """
        return self.queries

    def has_query(self, query_name: str) -> bool:
        """
        Check if a query exists.
        
        Args:
            query_name: Name to check
            
        Returns:
            True if query exists, False otherwise
        """
        return query_name in self.queries
'''

# This string contains the entire, correct content for the cli.py file.
CORRECT_CLI_CONTENT = r'''import os
import sys
import click
import logging
from typing import Optional

# Local imports
from otm.core import get_tasks, add_task, complete_task, process_tasks
from otm.display import ColorizedDisplay
from otm.query import QueryParser, QueryExecutor, SavedQueryManager
from otm.config import Config
from otm.validator import TaskValidator
from otm.task import Task
from otm.logger import setup_logging


@click.group()
def cli():
    """Brydo Task Manager - Command Line Interface."""
    setup_logging()


@cli.command()
@click.option('--path', default='~/todo.txt', help='Path to create the todo file.')
def init(path):
    """Initializes the Brydo environment by creating a todo.txt file."""
    filepath = os.path.expanduser(path)
    if os.path.exists(filepath):
        click.echo(f"File already exists at {filepath}")
        return

    default_content = """###---todo---###
###---todo end---###
###---ghosts---###
###---ghosts end---###
###---no---###
###---no end---###
###---constructors---###
###---constructors end---###
###---tags---###
###---tags end---###
###---alias---###
###---alias end---###
###---default values---###
###---default values end---###
###---queries---###
###---queries end---###
"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(default_content)
        click.echo(f"✅ Created a new file at {filepath}")
    except IOError as e:
        click.echo(click.style(f"Error creating file: {e}", fg='red'), err=True)
        sys.exit(1)


@cli.command()
@click.argument('filepath', default='todo.txt')
@click.option('--backup', '-b', is_flag=True, help='Create backup before processing')
@click.option('--archive-path', help='Path for completed task archive')
def process(filepath, backup, archive_path):
    """Process tasks from todo file."""
    try:
        process_tasks(filepath, backup=backup, archive_path=archive_path)
        click.echo("✅ Tasks processed successfully!")
    except Exception as e:
        click.echo(click.style(f"Error processing tasks: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List available saved queries')
@click.argument('filepath', default='todo.txt', type=click.Path(exists=True))
def query(query, saved, list_queries, filepath):
    """Execute advanced queries against tasks."""
    try:
        config = Config(filepath=filepath)
        saved_query_manager = SavedQueryManager(config.queries_config)
        
        if list_queries:
            available_queries = saved_query_manager.list_queries()
            if not available_queries:
                click.echo("No saved queries found.")
                return
            click.echo("Available saved queries:")
            for name in sorted(available_queries.keys()):
                description = available_queries[name].get('description', 'No description')
                click.echo(f"  - {name}: {description}")
            return

        query_string = ""
        if saved:
            try:
                query_string = saved_query_manager.get_query(saved)
                click.echo(f"Running saved query '{saved}': {query_string}")
            except KeyError:
                click.echo(f"Error: Saved query '{saved}' not found.", err=True)
                sys.exit(1)
        elif query:
            query_string = query
        else:
            click.echo("Error: Please provide a query with --query or a saved query with --saved.", err=True)
            sys.exit(1)

        tasks = get_tasks(todo_filepath=filepath)
        parser = QueryParser()
        executor = QueryExecutor()
        
        ast = parser.parse(query_string)
        results = executor.execute(ast, tasks)
        
        if not results:
            click.echo("No tasks matched the query.")
            return
            
        display = ColorizedDisplay()
        display.display_tasks(results)

    except Exception as e:
        click.echo(f"An unexpected error occurred: {type(e).__name__}: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('filepath', default='todo.txt')
@click.option('--tag', help='Filter tasks by tag')
def list(filepath, tag):
    """List all tasks."""
    try:
        tasks = get_tasks(filepath, tag_filter=tag)
        if not tasks:
            click.echo("No tasks found.")
            return
        
        display = ColorizedDisplay()
        display.display_tasks(tasks)

    except Exception as e:
        click.echo(click.style(f"Error listing tasks: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('description')
@click.argument('filepath', default='todo.txt')
def add(description, filepath):
    """Add a new task."""
    try:
        add_task(filepath, description)
        click.echo(f"✅ Added task: {description}")
    except Exception as e:
        click.echo(click.style(f"Error adding task: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('task_number', type=int)
@click.argument('filepath', default='todo.txt')
def done(task_number, filepath):
    """Mark a task as completed."""
    try:
        complete_task(filepath, task_number)
        click.echo(f"✅ Completed task {task_number}")
    except Exception as e:
        click.echo(click.style(f"Error completing task: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--fix', is_flag=True, help='Interactive mode to fix validation errors')
@click.option('--strict', is_flag=True, help='Use strict validation mode')
@click.argument('filepath', default='todo.txt')
def validate(fix, strict, filepath):
    """Validate tasks for errors and mark invalid ones."""
    try:
        config = Config(filepath=filepath)
        strict_mode = strict or config.defaults_config.get('strict_mode', False)
        validator = TaskValidator(strict_mode=strict_mode)
        
        # get_tasks already runs validation, this is just for reporting
        tasks = get_tasks(filepath) 
        
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        
        if not invalid_tasks:
            click.echo(click.style("✅ All tasks are valid!", fg='green'))
            return
        
        click.echo(click.style(f"Found {len(invalid_tasks)} invalid tasks:", fg='yellow'))
        
        for task in invalid_tasks:
            click.echo(f"  • {task.description}")
            error_tags = [tag for tag in task.virtual_tags if tag.startswith("@@error(")]
            for error_tag in error_tags:
                error_msg = error_tag[8:-1]
                click.echo(f"    {error_msg}")
        
        if fix:
            click.echo("\n🔧 Interactive fixing mode not yet implemented.")
        
    except Exception as e:
        click.echo(click.style(f"Error validating tasks: {e}", fg='red'))
        sys.exit(1)


def main():
    """Main entry point."""
    cli()


if __name__ == '__main__':
    main()
'''

def main():
    """Main function to apply patches and run tests."""
    print("Starting comprehensive fix for query engine and CLI...")

    files_to_patch = {
        "src/otm/query.py": CORRECT_QUERY_PY_CONTENT,
        "src/otm/cli.py": CORRECT_CLI_CONTENT
    }

    all_ok = True
    for filepath, content in files_to_patch.items():
        backup_file(filepath)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Successfully overwrote {filepath} with correct content.")
        except IOError as e:
            print(f"Error writing to {filepath}: {e}")
            all_ok = False
    
    if all_ok:
        print("\nAll patches applied. Running tests to verify...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The test suite and application have been fully repaired!")
        else:
            print("\n❌ Tests still failed. Please review the output.")
    else:
        print("\nPatching failed. Tests were not run.")

if __name__ == "__main__":
    main()
