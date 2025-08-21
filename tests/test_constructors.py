"""
Tests for the ConstructorProcessor.
"""
from src.parser import Parser
from src.processor import ConstructorProcessor

def test_constructor_applies_attributes_to_children():
    """
    Tests that a constructor task applies its tags and recurrence
    to its direct children.
    """
    raw_lines = [
        "$ Weekly review r:freq=weekly @review",
        "    1. Prep document",
        "    2. Email team for agenda items"
    ]
    
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)
    
    # The tasks list will contain the constructor and its two children
    assert len(tasks) == 3
    
    processor = ConstructorProcessor()
    processor.process(tasks)
    
    # After processing, check the children for inherited attributes
    child1 = tasks[1]
    child2 = tasks[2]
    
    assert "review" in child1.tags
    assert child1.recurrence is not None
    assert child1.recurrence.get("freq") == "weekly"
    
    assert "review" in child2.tags
    assert child2.recurrence is not None
    assert child2.recurrence.get("freq") == "weekly"
