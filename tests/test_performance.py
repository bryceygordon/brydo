"""
Performance tests for Feature 8.1: Performance Optimization
"""
import pytest
import time
import os
from datetime import date, timedelta
from otm.parser import Parser
from otm.core import get_tasks
from otm.config import Config


class TestBasicPerformance:
    """Basic performance tests for the task management system."""
    
    def create_test_file(self, tmp_path, task_count: int = 100) -> str:
        """Create a test todo.txt file with specified number of tasks."""
        tasks = []
        base_date = date.today()
        
        for i in range(task_count):
            if i % 10 == 0:
                # Complex task
                task = f"Complex task {i} @work @project p:{(i % 5) + 1} d:{base_date + timedelta(days=i % 30)}"
            elif i % 5 == 0:
                # Medium task
                task = f"Medium task {i} @category p:{(i % 3) + 1}"
            else:
                # Simple task
                task = f"Simple task {i} @basic"
            
            tasks.append(task)
        
        content = "###---todo---###\n"
        for task in tasks:
            content += f"{task}\n"
        content += """###---todo end---###
###---ghosts---###
###---ghosts end---###
###---no---###
###---no end---###
###---constructors---###
###---constructors end---###
###---tags---###
###---tags end---###
###---alias---###
###---alias end---###
###---default values---###
validation_enabled: true
strict_mode: false
###---default values end---###
###---queries---###
###---queries end---###
###---colors---###
###---colors end---###
"""
        
        test_file = tmp_path / f"test_todo_{task_count}.txt"
        test_file.write_text(content)
        return str(test_file)

    def test_parser_performance_small(self, tmp_path):
        """Test parser performance with 100 tasks."""
        test_file = self.create_test_file(tmp_path, 100)
        config = Config(filepath=test_file)
        parser = Parser()
        
        start_time = time.time()
        tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw, config.no_raw)
        duration = time.time() - start_time
        
        assert len(tasks) == 100
        assert duration < 1.0, f"Parsing 100 tasks took {duration:.3f}s (should be < 1.0s)"
        print(f"✅ 100 tasks parsed in {duration:.3f}s")

    def test_parser_performance_medium(self, tmp_path):
        """Test parser performance with 500 tasks."""
        test_file = self.create_test_file(tmp_path, 500)
        config = Config(filepath=test_file)
        parser = Parser()
        
        start_time = time.time()
        tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw, config.no_raw)
        duration = time.time() - start_time
        
        assert len(tasks) == 500
        assert duration < 2.0, f"Parsing 500 tasks took {duration:.3f}s (should be < 2.0s)"
        print(f"✅ 500 tasks parsed in {duration:.3f}s")

    def test_full_processing_performance(self, tmp_path):
        """Test full processing pipeline performance."""
        test_file = self.create_test_file(tmp_path, 200)
        
        start_time = time.time()
        tasks = get_tasks(test_file)
        duration = time.time() - start_time
        
        assert len(tasks) >= 200
        assert duration < 5.0, f"Full processing took {duration:.3f}s (should be < 5.0s)"
        print(f"✅ {len(tasks)} tasks processed in {duration:.3f}s")


class TestMemoryEfficiency:
    """Memory usage tests."""
    
    def test_task_creation_scaling(self):
        """Test that task creation scales reasonably."""
        from otm.task import Task
        
        # Create tasks and measure time
        start_time = time.time()
        tasks = []
        
        for i in range(1000):
            task = Task(
                raw_line=f"Test task {i}",
                description=f"Test task {i}",
                tags=['test'],
                priority=i % 5
            )
            tasks.append(task)
        
        duration = time.time() - start_time
        assert len(tasks) == 1000
        assert duration < 1.0, f"Creating 1000 tasks took {duration:.3f}s"
        print(f"✅ 1000 tasks created in {duration:.3f}s")
