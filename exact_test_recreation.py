
import sys
sys.path.insert(0, "src") 
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

# Recreate the EXACT test scenario
todo_filepath = "exact_test.txt"
initial_content = [
    "###---todo---###",
    "task with priority p:1", 
    "a simple task with no attributes",
    "task with a due date d:2025-08-25",
    "a higher priority task p:5",
    "###---todo end---###"
]

with open(todo_filepath, "w") as f:
    f.write("\n".join(initial_content))

print("Initial content:")
print("\n".join(initial_content))

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mocked_parser_date:
    with patch('otm.processor.date') as mocked_processor_date:
        mocked_parser_date.today.return_value = mock_today
        mocked_processor_date.today.return_value = mock_today
        
        process_tasks(todo_filepath=todo_filepath)

final_content_lines = open(todo_filepath).read().strip().split('\n')

print("\nFinal content:")
for i, line in enumerate(final_content_lines):
    print(f"{i}: '{line}'")

# Filter exactly like the test
task_lines_only = [
    line for line in final_content_lines
    if (line.strip() and 
        not line.startswith("###---") and
        not line.endswith("---###"))
]

print(f"\nFiltered task lines ({len(task_lines_only)}):")
for line in task_lines_only:
    print(f"  '{line}'")

print("\nExpected:")
expected_content = [
    "4 a higher priority task p:5 c:2025-08-20",
    "1 task with priority p:1 c:2025-08-20", 
    "3 task with a due date c:2025-08-20 d:2025-08-25",
    "2 a simple task with no attributes c:2025-08-20",
]
for line in expected_content:
    print(f"  '{line}'")
