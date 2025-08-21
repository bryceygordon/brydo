"""
Tests for the NumberingProcessor.
"""
from otm.task import Task
from otm.processor import NumberingProcessor

def test_number_recycling():
    tasks = [
        Task(raw_line="task 1", description="task 1", number=1),
        Task(raw_line="task 2", description="task 2", number=2),
        Task(raw_line="task 4", description="task 4", number=4), # Gap at 3
        Task(raw_line="new task A", description="new task A"),
        Task(raw_line="new task B", description="new task B"),
    ]
    processor = NumberingProcessor()
    processor.process(tasks)
    task_a = next(t for t in tasks if t.description == "new task A")
    task_b = next(t for t in tasks if t.description == "new task B")
    assert task_a.number == 3
    assert task_b.number == 5
