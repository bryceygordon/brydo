from otm.parser import Parser
from otm.processor import ConstructorProcessor
def test_constructor_applies_attributes_to_children():
    raw_lines = [
        "$ Weekly review r:freq=weekly @review",
        "    1. Prep document",
        "    2. Email team for agenda items"
    ]
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)
    processor = ConstructorProcessor()
    processor.process(tasks)
    child1, child2 = tasks[1], tasks[2]
    assert "review" in child1.tags
    assert child1.recurrence and child1.recurrence.get("freq") == "weekly"
    assert "review" in child2.tags
    assert child2.recurrence and child2.recurrence.get("freq") == "weekly"
