
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

print("=== DEEP DEBUG TEST ===")

test_content = """###---todo---###
simple task
###---todo end---###"""

with open("deep_debug.txt", "w") as f:
    f.write(test_content)

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        print("\n--- CALLING PROCESS_TASKS ---")
        process_tasks("deep_debug.txt")
        print("--- PROCESS_TASKS COMPLETE ---\n")

print("Final result:")
with open("deep_debug.txt", "r") as f:
    print(f.read())
