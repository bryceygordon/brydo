"""
Tests for advanced features like aliases and constructors.
"""
from src.parser import Parser
from src.processor import AliasProcessor

def test_alias_expansion():
    """
    Tests that the AliasProcessor correctly expands a recurrence alias.
    """
    # Setup
    parser = Parser()
    tasks = parser.parse_lines(["A task with an alias r:fortnightly"])
    
    alias_config = {
        "aliases": [
            {"fortnightly": "freq=weekly;interval=2"}
        ]
    }
    processor = AliasProcessor(alias_config)
    
    # Action
    processor.process(tasks)
    
    # Assert
    task = tasks[0]
    assert isinstance(task.recurrence, dict)
    assert task.recurrence.get("freq") == "weekly"
    assert task.recurrence.get("interval") == "2"

