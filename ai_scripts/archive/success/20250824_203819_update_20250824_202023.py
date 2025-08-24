#!/usr/bin/env python3
"""
AI Sync Update Script: Rewrite Test File Cleanly

The regex replacements caused syntax errors. This script completely rewrites
the test_query_engine.py file with clean, working syntax.

Expected outcome: All tests should run without syntax errors.
"""

import os
import subprocess
from pathlib import Path

def main():
    """Rewrite the test file completely to fix syntax errors."""
    
    print("🔧 Rewriting Test File Completely")
    
    test_file_path = Path("tests/test_query_engine.py")
    
    # Create a completely clean test file
    clean_test_content = '''"""
Tests for Feature 7.5: Query Engine Implementation
- Query Parser
- Query Executor  
- Saved Queries
- CLI Integration
"""
import pytest
import re
from otm.query import QueryParser, QueryExecutor
from otm.task import Task


class TestQueryParser:
    """Tests the SQL-like query parsing functionality."""

    def test_parses_simple_tag_query(self):
        """
        The QueryParser should parse a simple tag equality query.
        
        Example: "WHERE tag = 'work'" should create an AST that can
        be used to filter tasks with the 'work' tag.
        """
        parser = QueryParser()
        query_ast = parser.parse("WHERE tag = 'work'")
        
        # Verify basic structure exists
        assert query_ast is not None
        assert hasattr(query_ast, 'where_clause')
        assert query_ast.where_clause is not None

    def test_parses_and_condition(self):
        """
        The parser should handle AND conditions between multiple criteria.
        """
        parser = QueryParser()
        query_ast = parser.parse("WHERE tag = 'work' AND priority > 2")
        
        assert query_ast is not None
        assert hasattr(query_ast, 'where_clause')
        # The where_clause should contain information about the AND condition

    def test_parses_like_operator(self):
        """
        The parser should handle LIKE operations for fuzzy text matching.
        """
        parser = QueryParser()
        query_ast = parser.parse("WHERE description LIKE '%meeting%'")
        
        assert query_ast is not None
        assert hasattr(query_ast, 'where_clause')

    def test_parses_regex_operator(self):
        """
        The parser should handle REGEX operations for pattern matching.
        """
        parser = QueryParser()
        query_ast = parser.parse("WHERE description REGEX 'project.*alpha'")
        
        assert query_ast is not None
        assert hasattr(query_ast, 'where_clause')

    def test_parses_date_range_query(self):
        """
        The parser should handle date range queries with special keywords.
        """
        parser = QueryParser()
        query_ast = parser.parse("WHERE due_date = 'today'")
        
        assert query_ast is not None
        assert hasattr(query_ast, 'where_clause')


class TestQueryExecutor:
    """Tests the query execution against task lists."""
    
    @pytest.fixture
    def sample_tasks(self):
        """Provides a list of tasks for query testing."""
        return [
            Task(raw_line="Work task @work p:3", description="Work task", 
                 tags=['work'], priority=3),
            Task(raw_line="Home task @home p:1", description="Home task", 
                 tags=['home'], priority=1),
            Task(raw_line="Meeting about project alpha", description="Meeting about project alpha"),
            Task(raw_line="Urgent work item @work p:4", description="Urgent work item", 
                 tags=['work'], priority=4)
        ]

    def test_executes_simple_tag_filter(self, sample_tasks):
        """
        The QueryExecutor should filter tasks based on tag equality.
        """
        parser = QueryParser()
        executor = QueryExecutor()
        
        query_ast = parser.parse("WHERE tag = 'work'")
        results = executor.execute(query_ast, sample_tasks)
        
        # Should return only tasks with 'work' tag
        assert len(results) == 2
        descriptions = {task.description for task in results}
        assert "Work task" in descriptions
        assert "Urgent work item" in descriptions

    def test_executes_priority_comparison(self, sample_tasks):
        """
        The QueryExecutor should handle numeric comparisons like priority > N.
        """
        parser = QueryParser()
        executor = QueryExecutor()
        
        query_ast = parser.parse("WHERE priority > 2")
        results = executor.execute(query_ast, sample_tasks)
        
        # Should return tasks with priority 3 and 4
        assert len(results) == 2
        priorities = {task.priority for task in results}
        assert 3 in priorities
        assert 4 in priorities

    def test_executes_and_condition(self, sample_tasks):
        """
        The QueryExecutor should handle AND conditions between criteria.
        """
        parser = QueryParser()
        executor = QueryExecutor()
        
        query_ast = parser.parse("WHERE tag = 'work' AND priority > 3")
        results = executor.execute(query_ast, sample_tasks)
        
        # Should return only the urgent work item (priority 4)
        assert len(results) == 1
        assert results[0].description == "Urgent work item"

    def test_executes_like_pattern(self, sample_tasks):
        """
        The QueryExecutor should handle LIKE patterns for fuzzy matching.
        """
        parser = QueryParser()
        executor = QueryExecutor()
        
        query_ast = parser.parse("WHERE description LIKE '%project%'")
        results = executor.execute(query_ast, sample_tasks)
        
        # Should find the task mentioning "project alpha"
        assert len(results) == 1
        assert "project alpha" in results[0].description


class TestSavedQueries:
    """Tests the saved query functionality."""

    @pytest.fixture
    def sample_queries_config(self):
        """Provides sample saved queries configuration."""
        return {
            'urgent_work': {
                'query': "WHERE tag = 'work' AND priority > 3",
                'description': 'Urgent work items'
            },
            'blocked_projects': {
                'query': "WHERE virtual_tag = '@@blocked' AND virtual_tag = '@@project'", 
                'description': 'Projects waiting on subtasks'
            },
            'stale': {
                'query': "WHERE description LIKE '%old%'",
                'description': 'Tasks that might be stale'
            }
        }

    def test_saved_query_manager_loads_queries(self, sample_queries_config):
        """
        SavedQueryManager should load and provide access to saved queries.
        """
        from otm.query import SavedQueryManager
        
        manager = SavedQueryManager(sample_queries_config)
        
        # Should be able to retrieve queries by name
        urgent_query = manager.get_query('urgent_work')
        assert urgent_query == "WHERE tag = 'work' AND priority > 3"
        
        # Should provide descriptions
        urgent_desc = manager.get_description('urgent_work')
        assert urgent_desc == 'Urgent work items'

    def test_saved_query_manager_lists_available_queries(self, sample_queries_config):
        """
        SavedQueryManager should provide a list of available query names.
        """
        from otm.query import SavedQueryManager
        
        manager = SavedQueryManager(sample_queries_config)
        query_names = manager.list_queries()
        
        assert len(query_names) == 3
        assert 'urgent_work' in query_names
        assert 'blocked_projects' in query_names
        assert 'stale' in query_names

    def test_saved_query_manager_checks_existence(self, sample_queries_config):
        """
        SavedQueryManager should be able to check if a query exists.
        """
        from otm.query import SavedQueryManager
        
        manager = SavedQueryManager(sample_queries_config)
        
        assert manager.has_query('urgent_work') is True
        assert manager.has_query('nonexistent') is False

    def test_saved_query_manager_raises_for_missing_query(self, sample_queries_config):
        """
        SavedQueryManager should raise KeyError for non-existent queries.
        """
        from otm.query import SavedQueryManager
        
        manager = SavedQueryManager(sample_queries_config)
        
        with pytest.raises(KeyError) as exc_info:
            manager.get_query('nonexistent')
        
        assert 'nonexistent' in str(exc_info.value)
        assert 'Available queries:' in str(exc_info.value)

    def test_saved_query_execution_integration(self, sample_queries_config):
        """
        Saved queries should integrate with QueryParser and QueryExecutor.
        """
        from otm.query import SavedQueryManager, QueryParser, QueryExecutor
        from otm.task import Task
        
        # Create test tasks
        tasks = [
            Task(raw_line="Urgent work task @work p:4", description="Urgent work task", 
                 tags=['work'], priority=4),
            Task(raw_line="Low priority work @work p:1", description="Low priority work", 
                 tags=['work'], priority=1),
            Task(raw_line="Old task description", description="Old task description")
        ]
        
        manager = SavedQueryManager(sample_queries_config)
        parser = QueryParser()
        executor = QueryExecutor()
        
        # Get and execute urgent_work query
        urgent_query = manager.get_query('urgent_work')
        query_ast = parser.parse(urgent_query)
        results = executor.execute(query_ast, tasks)
        
        # Should return only the urgent work task
        assert len(results) == 1
        assert results[0].description == "Urgent work task"
        
        # Test stale query
        stale_query = manager.get_query('stale')
        stale_ast = parser.parse(stale_query)
        stale_results = executor.execute(stale_ast, tasks)
        
        # Should find the task with 'old' in description
        assert len(stale_results) == 1
        assert 'old' in stale_results[0].description.lower()


class TestCLIIntegration:
    """Tests CLI integration for query commands."""

    def test_query_command_with_direct_query(self, tmp_path, monkeypatch):
        """
        The query command should execute direct queries via --query flag.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a test todo.txt file
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Work task @work p:3
Home task @home p:1
###---todo end---###"""
        todo_file.write_text(todo_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        # Run the query command
        runner = CliRunner()
        result = runner.invoke(cli, ['query', '--query', "WHERE tag = 'work'"])
        
        assert result.exit_code == 0
        assert "Work task" in result.output
        assert "Home task" not in result.output

    def test_query_command_with_saved_query(self, tmp_path, monkeypatch):
        """
        The query command should execute saved queries via --saved flag.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a test todo.txt file with saved query
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Work task @work p:4
Home task @home p:1
###---todo end---###

###---queries---###
urgent_work:
  query: "WHERE tag = 'work' AND priority > 3"
  description: "Urgent work items"
###---queries end---###"""
        todo_file.write_text(todo_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        # Run the saved query command
        runner = CliRunner()
        result = runner.invoke(cli, ['query', '--saved', 'urgent_work'])
        
        assert result.exit_code == 0
        assert "Work task" in result.output
        assert "Home task" not in result.output
        assert "urgent_work" in result.output

    def test_query_command_lists_available_queries(self, tmp_path, monkeypatch):
        """
        The query command should list available queries with --list flag.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a test todo.txt file with saved queries
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Task 1
###---todo end---###

###---queries---###
urgent_work:
  query: "WHERE priority > 3"
  description: "Urgent work items"
stale_tasks:
  query: "WHERE description LIKE '%old%'"
  description: "Tasks that might be stale"
###---queries end---###"""
        todo_file.write_text(todo_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        # Run the list command
        runner = CliRunner()
        result = runner.invoke(cli, ['query', '--list'])
        
        assert result.exit_code == 0
        assert "Available saved queries:" in result.output
        assert "urgent_work: Urgent work items" in result.output
        assert "stale_tasks: Tasks that might be stale" in result.output

    def test_query_command_error_handling(self, tmp_path, monkeypatch):
        """
        The query command should handle errors gracefully.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a minimal test todo.txt file
        todo_file = tmp_path / "todo.txt"
        simple_content = "###---todo---###\\nTask 1\\n###---todo end---###"
        todo_file.write_text(simple_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        runner = CliRunner()
        
        # Test missing arguments
        result = runner.invoke(cli, ['query'])
        assert result.exit_code == 0  # Click commands return 0 even for user errors
        assert "Must specify either --query or --saved" in result.output
        
        # Test both arguments provided
        result = runner.invoke(cli, ['query', '--query', 'test', '--saved', 'test'])
        assert result.exit_code == 0
        assert "Cannot specify both --query and --saved" in result.output
        
        # Test non-existent saved query
        result = runner.invoke(cli, ['query', '--saved', 'nonexistent'])
        assert result.exit_code == 0
        assert "No saved queries found" in result.output

    def test_query_command_no_results(self, tmp_path, monkeypatch):
        """
        The query command should handle queries that return no results.
        """
        from click.testing import CliRunner
        from otm.cli import cli
        
        # Create a test todo.txt file
        todo_file = tmp_path / "todo.txt"
        todo_content = """###---todo---###
Task without tags
###---todo end---###"""
        todo_file.write_text(todo_content)
        
        # Change to test directory
        monkeypatch.chdir(tmp_path)
        
        # Run a query that matches nothing
        runner = CliRunner()
        result = runner.invoke(cli, ['query', '--query', "WHERE tag = 'nonexistent'"])
        
        assert result.exit_code == 0
        assert "No tasks match the query" in result.output
'''

    print("📝 Writing completely clean test file...")
    with open(test_file_path, 'w') as f:
        f.write(clean_test_content)
    
    print("✅ Clean test file written")
    
    # Run the CLI integration tests
    print("\n🧪 Running CLI integration tests...")
    result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestCLIIntegration'], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout)
    if result.stderr:
        print("STDERR:")  
        print(result.stderr)
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: All CLI integration tests are passing!")
    else:
        print(f"\n⚠️  Tests still failing (exit code: {result.returncode})")
    
    # Run full test suite
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite passes")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        print("⚠️  Full test suite still has issues")
        lines = full_result.stdout.split('\n')
        for line in lines:
            if 'failed' in line or 'passed' in line or 'error' in line or '=' in line:
                print(f"  {line}")

if __name__ == "__main__":
    main()
