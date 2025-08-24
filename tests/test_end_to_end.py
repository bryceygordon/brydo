"""
End-to-end test for the main application workflow.
"""
import os
from datetime import date
from otm.core import process_tasks

def test_full_process_run(tmp_path, mocker):
    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_parser_date = mocker.patch('otm.parser.date')
    mocked_parser_date.today.return_value = mock_today
    mocked_processor_date = mocker.patch('otm.processor.date')
    mocked_processor_date.today.return_value = mock_today

    todo_filepath = tmp_path / "todo.txt"
    initial_content = [
        "###---todo---###",
        "task with priority p:1",
        "a simple task with no attributes",
        "task with a due date d:2025-08-25",
        "a higher priority task p:5",
        "###---todo end---###"
    ]
    todo_filepath.write_text("\n".join(initial_content), encoding='utf-8')
    
    process_tasks(todo_filepath=str(todo_filepath))
    
    final_content_lines = todo_filepath.read_text(encoding='utf-8').strip().split('\n')
    
    # --- CORRECTED ASSERTION ---
    # Filter out the section markers so we only test the task content.
    task_lines_only = [
        line for line in final_content_lines
        if (line.strip() and 
            not line.startswith("###---") and
            not line.endswith("---###"))
    ]
    
    expected_content = [
        "4 a higher priority task p:5 c:2025-08-20",
        "1 task with priority p:1 c:2025-08-20",
        "3 task with a due date c:2025-08-20 d:2025-08-25",
        "2 a simple task with no attributes c:2025-08-20",
    ]
    assert set(task_lines_only) == set(expected_content)
