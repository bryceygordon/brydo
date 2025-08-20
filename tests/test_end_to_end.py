"""
End-to-end test for the main application workflow.
"""
import os
from datetime import date
from src.main import main as otm_main # Rename to avoid conflict with pytest's main

def test_full_process_run(tmp_path, mocker):
    """
    Tests the full read -> parse -> sort -> compose -> write cycle.
    """
    # --- Setup ---
    mock_today = date(2025, 8, 20)
    mock_date = mocker.patch('src.parser.date')
    mock_date.today.return_value = mock_today

    todo_filepath = tmp_path / "todo.txt"
    initial_content = [
        "###---todo---###",
        "task with priority p:1", # Priority 1, No Due Date
        "a simple task with no attributes", # Priority 0, No Due Date
        "task with a due date d:2025-08-25", # Priority 0, Due Date
        "a higher priority task p:5", # Priority 5, No Due Date
        "###---todo end---###"
    ]
    todo_filepath.write_text("\n".join(initial_content), encoding='utf-8')

    os.chdir(tmp_path)

    # --- Execution ---
    otm_main(todo_filepath=str(todo_filepath))

    # --- Verification ---
    final_content_text = todo_filepath.read_text(encoding='utf-8').strip()
    final_content_lines = final_content_text.split('\n')
    
    # --- Corrected Expected Order ---
    # 1. Highest priority (p:5)
    # 2. Next highest priority (p:1)
    # 3. Next highest priority (p:0), this one has a due date, so it comes first
    # 4. Next highest priority (p:0), this one has no due date, so it comes last
    expected_content = [
        "a higher priority task p:5 c:2025-08-20",
        "task with priority p:1 c:2025-08-20",
        "task with a due date c:2025-08-20 d:2025-08-25",
        "a simple task with no attributes c:2025-08-20",
    ]

    assert final_content_lines == expected_content
