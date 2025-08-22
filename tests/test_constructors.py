from otm.parser import Parser
from otm.processor import ConstructorProcessor
from otm.config import Config
from otm.core import get_tasks

def test_constructor_applies_attributes_to_children():
    """
    Tests that an inline constructor task applies its tags and recurrence
    to its direct children.
    """
    raw_lines = [
        "$ Weekly review r:freq=weekly @review",
        "    1. Prep document",
        "    2. Email team for agenda items"
    ]
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)
    processor = ConstructorProcessor({}) 
    processor.process(tasks)
    child1, child2 = tasks[1], tasks[2]
    assert "review" in child1.tags
    assert child1.recurrence and child1.recurrence.get("freq") == "weekly"
    assert "review" in child2.tags
    assert child2.recurrence and child2.recurrence.get("freq") == "weekly"

def test_defined_constructor_is_parsed(tmp_path):
    """
    Tests that constructor definitions are correctly parsed from the config file.
    """
    todo_content = """
###---constructors---###
daily:
  str: "this is a property constructer"
  freq: daily
  tags: "@cool-functionality"
###---constructors end---###
"""
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text(todo_content)
    config = Config(filepath=str(todo_file))
    assert 'daily' in config.constructors_config
    assert config.constructors_config['daily']['str'] == "this is a property constructer"
    assert config.constructors_config['daily']['freq'] == 'daily'
    assert config.constructors_config['daily']['tags'] == '@cool-functionality'

def test_named_constructor_applies_attributes(tmp_path):
    """
    Tests that a named constructor call ($ daily) correctly applies the
    defined attributes to its children.
    """
    todo_content = """
###---todo---###
$ daily
    - Standup meeting
###---todo end---###
###---constructors---###
daily:
  str: "Daily"
  freq: "daily"
  tags: "@meeting"
###---constructors end---###
"""
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text(todo_content)
    tasks = get_tasks(todo_filepath=str(todo_file))
    standup_task = next(t for t in tasks if "Standup meeting" in t.description)
    assert "meeting" in standup_task.tags
    assert standup_task.recurrence and standup_task.recurrence.get("freq") == "daily"

def test_named_constructor_prepends_string(tmp_path):
    """
    Tests that a named constructor call prepends its 'str' attribute
    to the description of its children.
    """
    todo_content = """
###---todo---###
$ daily
    - Standup meeting
###---todo end---###
###---constructors---###
daily:
  str: "Daily Review:"
###---constructors end---###
"""
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text(todo_content)

    tasks = get_tasks(todo_filepath=str(todo_file))
    standup_task = next(t for t in tasks if "Standup meeting" in t.description)

    assert standup_task.description == "Daily Review: Standup meeting"
