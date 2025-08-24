#!/usr/bin/env python3
"""
AI Sync Update Script: Implement Saved Queries Functionality

This script implements the saved queries feature for the Query Engine.
Users can define queries in their todo.txt config and reference them by name.

Expected outcome: Saved query tests should pass and config parsing should work.
"""

import os
import subprocess
from pathlib import Path
import re

def main():
    """Implement saved queries functionality."""
    
    print("🚀 Implementing Saved Queries Functionality (Feature 7.5)")
    
    # Step 1: Add SavedQueryManager to query.py
    print("📝 Adding SavedQueryManager to src/otm/query.py...")
    
    query_file_path = Path("src/otm/query.py")
    
    # Read current query.py content
    with open(query_file_path, 'r') as f:
        current_content = f.read()
    
    # Add SavedQueryManager class at the end
    saved_query_manager_code = '''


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
'''
    
    # Write updated content
    updated_content = current_content + saved_query_manager_code
    
    with open(query_file_path, 'w') as f:
        f.write(updated_content)
    
    print("✅ SavedQueryManager added to query.py")
    
    # Step 2: Update config.py to parse queries section
    print("📝 Updating src/otm/config.py to parse queries section...")
    
    config_file_path = Path("src/otm/config.py")
    
    # Read current config content
    with open(config_file_path, 'r') as f:
        config_content = f.read()
    
    # Find the __init__ method and add queries_config initialization
    init_pattern = r"(self\.defaults_config = \{\})"
    replacement = r"\1\n        self.queries_config = {}"
    config_content = re.sub(init_pattern, replacement, config_content)
    
    # Find _load_and_parse_file method and add queries section parsing
    parse_pattern = r"(defaults_content = self\._extract_section\(content, 'default values', is_yaml=True\))"
    parse_replacement = r"\1\n            queries_content = self._extract_section(content, 'queries', is_yaml=True)"
    config_content = re.sub(parse_pattern, parse_replacement, config_content)
    
    # Find where config sections are loaded and add queries loading
    load_pattern = r"(if defaults_content: self\.defaults_config = yaml\.safe_load.*?or \{\})"
    load_replacement = r"\1\n            if queries_content: self.queries_config = yaml.safe_load('\n'.join(queries_content)) or {}"
    config_content = re.sub(load_pattern, load_replacement, config_content, flags=re.DOTALL)
    
    # Add import for re module at top
    if "import re" not in config_content:
        import_pattern = r"(import os\nimport re)"
        if "import os" in config_content and "import re" not in config_content:
            config_content = config_content.replace("import os", "import os\nimport re")
    
    with open(config_file_path, 'w') as f:
        f.write(config_content)
    
    print("✅ Config.py updated to parse queries section")
    
    # Step 3: Update the test file to replace placeholder with real tests
    print("📝 Updating tests/test_query_engine.py with real saved query tests...")
    
    test_file_path = Path("tests/test_query_engine.py")
    
    # Read current test content
    with open(test_file_path, 'r') as f:
        test_content = f.read()
    
    # Replace the placeholder saved queries test class
    new_saved_queries_tests = '''class TestSavedQueries:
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
        assert 'old' in stale_results[0].description.lower()'''
    
    # Replace the placeholder test class
    pattern = r"class TestSavedQueries:.*?pass"
    test_content = re.sub(pattern, new_saved_queries_tests, test_content, flags=re.DOTALL)
    
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    print("✅ Test file updated with real saved query tests")
    
    # Step 4: Add import statement to top of test file
    print("📝 Adding required imports to test file...")
    
    with open(test_file_path, 'r') as f:
        test_content = f.read()
    
    # Add re import if not present
    if "import re" not in test_content:
        test_content = test_content.replace("import pytest", "import pytest\nimport re")
    
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    print("✅ Required imports added")
    
    # Step 5: Run the tests to see if our implementation works
    print("\n🧪 Running saved query tests...")
    result = subprocess.run(['pytest', '-xvs', 'tests/test_query_engine.py::TestSavedQueries'], 
                          capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout)
    if result.stderr:
        print("STDERR:")
        print(result.stderr)
    
    if result.returncode == 0:
        print("\n✅ SUCCESS: All saved query tests are passing!")
    else:
        print(f"\n⚠️  Some saved query tests failed (exit code: {result.returncode})")
        print("🔧 May need to debug the implementation")
    
    # Run full test suite to check for regressions
    print("\n🧪 Running full test suite...")
    full_result = subprocess.run(['pytest', '-q'], capture_output=True, text=True)
    
    if full_result.returncode == 0:
        print("✅ Full test suite passes - no regressions")
        print(f"📊 {full_result.stdout.strip()}")
    else:
        print("⚠️  Full test suite has issues")
        print("Output:")
        print(full_result.stdout)

if __name__ == "__main__":
    main()
