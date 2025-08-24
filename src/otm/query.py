"""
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
            if condition.field == 'tag':
                # Special handling for tags - check if tag is in task's tags
                return condition.value in (task.tags or [])
            return field_value == condition.value
        elif condition.operator == '!=':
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
        if field == 'tag':
            return task.tags
        elif field == 'description':
            return task.description
        elif field == 'priority':
            return task.priority
        elif field == 'due_date':
            return task.due_date
        elif field == 'creation_date':
            return task.creation_date
        elif field == 'start_date':
            return task.start_date
        elif field == 'completed':
            return task.is_completed
        elif field == 'number':
            return task.number
        else:
            # Check virtual tags
            if hasattr(task, 'virtual_tags') and task.virtual_tags:
                if field == 'virtual_tag':
                    return task.virtual_tags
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
        self.queries = queries_config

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

    def list_queries(self) -> List[str]:
        """
        Get a list of all available query names.
        
        Returns:
            List of query names
        """
        return list(self.queries.keys())

    def has_query(self, query_name: str) -> bool:
        """
        Check if a query exists.
        
        Args:
            query_name: Name to check
            
        Returns:
            True if query exists, False otherwise
        """
        return query_name in self.queries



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
        self.queries = queries_config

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

    def list_queries(self) -> List[str]:
        """
        Get a list of all available query names.
        
        Returns:
            List of query names
        """
        return list(self.queries.keys())

    def has_query(self, query_name: str) -> bool:
        """
        Check if a query exists.
        
        Args:
            query_name: Name to check
            
        Returns:
            True if query exists, False otherwise
        """
        return query_name in self.queries
