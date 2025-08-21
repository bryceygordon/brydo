from otm.parser import Parser
from otm.processor import AliasProcessor
def test_alias_expansion():
    tasks = Parser().parse_lines(["A task with an alias r:fortnightly"])
    processor = AliasProcessor({"aliases": [{"fortnightly": "freq=weekly;interval=2"}]})
    processor.process(tasks)
    task = tasks[0]
    assert isinstance(task.recurrence, dict)
    assert task.recurrence.get("freq") == "weekly"
    assert task.recurrence.get("interval") == "2"
