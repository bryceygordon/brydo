
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks, get_tasks
from unittest.mock import patch
from datetime import date

print("=== COMPARING GET_TASKS VS PROCESS_TASKS ===")

test_content = """###---todo---###
task with priority p:1
###---todo end---###"""

with open("compare_test.txt", "w") as f:
    f.write(test_content)

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        print("\n--- GET_TASKS RESULT ---")
        tasks = get_tasks("compare_test.txt")
        for task in tasks:
            print(f"Task: number={task.number}, desc='{task.description}', priority={task.priority}, created={task.creation_date}")
        
        print("\n--- PROCESS_TASKS CALL ---")
        process_tasks("compare_test.txt")
        
        print("\n--- FILE AFTER PROCESS_TASKS ---")
        with open("compare_test.txt", "r") as f:
            print(f.read())
