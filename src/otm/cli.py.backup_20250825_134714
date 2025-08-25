import os
import sys
import click
import logging
from typing import Optional

# Local imports
from otm.core import get_tasks, add_task, complete_task, process_tasks
from otm.display import ColorizedDisplay
from otm.query import QueryParser, QueryExecutor, SavedQueryManager
from otm.config import Config
from otm.validator import TaskValidator
from otm.task import Task
from otm.logger import setup_logging
from otm.brydo_config import get_brydo_config



def get_default_todo_path():
    """Get the default todo.txt path from configuration."""
    brydo_config = get_brydo_config()
    return brydo_config.get_todo_path()

@click.group()
def cli():
    """Brydo Task Manager - Command Line Interface."""
    setup_logging()


@cli.command()
@click.option('--path', default='~/todo.txt', help='Path to create the todo file.')
def init(path):
    """Initializes the Brydo environment by creating a todo.txt file."""
    filepath = os.path.expanduser(path)
    if os.path.exists(filepath):
        click.echo(f"File already exists at {filepath}")
        return

    default_content = """###---todo---###
###---todo end---###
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
###---default values end---###
###---queries---###
###---queries end---###
"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(default_content)
        click.echo(f"✅ Created a new file at {filepath}")
    except IOError as e:
        click.echo(click.style(f"Error creating file: {e}", fg='red'), err=True)
        sys.exit(1)


@cli.command()
@click.argument('filepath', default=None)
@click.option('--backup', '-b', is_flag=True, help='Create backup before processing')
@click.option('--archive-path', help='Path for completed task archive')
def process(filepath, backup, archive_path):
    """Process tasks from todo file."""
    if filepath is None:
        filepath = get_default_todo_path()
    try:
        process_tasks(filepath, backup=backup, archive_path=archive_path)
        click.echo("✅ Tasks processed successfully!")
    except Exception as e:
        click.echo(click.style(f"Error processing tasks: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List available saved queries')
@click.argument('filepath', default='todo.txt', type=click.Path(exists=True))
def query(query, saved, list_queries, filepath):
    """Execute advanced queries against tasks."""
    try:
        config = Config(filepath=filepath)
        saved_query_manager = SavedQueryManager(config.queries_config)
        
        if list_queries:
            available_queries = saved_query_manager.list_queries()
            if not available_queries:
                click.echo("No saved queries found.")
                return
            click.echo("Available saved queries:")
            for name in sorted(available_queries.keys()):
                description = available_queries[name].get('description', 'No description')
                click.echo(f"  - {name}: {description}")
            return

        query_string = ""
        if saved:
            try:
                query_string = saved_query_manager.get_query(saved)
                click.echo(f"Running saved query '{saved}': {query_string}")
            except KeyError:
                click.echo(f"Error: Saved query '{saved}' not found.", err=True)
                sys.exit(1)
        elif query:
            query_string = query
        else:
            click.echo("Error: Please provide a query with --query or a saved query with --saved.", err=True)
            sys.exit(1)

        tasks = get_tasks(todo_filepath=filepath)
        parser = QueryParser()
        executor = QueryExecutor()
        
        ast = parser.parse(query_string)
        results = executor.execute(ast, tasks)
        
        if not results:
            click.echo("No tasks matched the query.")
            return
            
        display = ColorizedDisplay(config.colors_config)
        display.display_tasks(results)

    except Exception as e:
        click.echo(f"An unexpected error occurred: {type(e).__name__}: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('filepath', default=None)
@click.option('--tag', help='Filter tasks by tag')
def list(filepath, tag):
    """List all tasks."""
    try:
        config = Config(filepath)
        tasks = get_tasks(filepath, tag_filter=tag)
        if not tasks:
            click.echo("No tasks found.")
            return
        
        display = ColorizedDisplay(config.colors_config)
        display.display_tasks(tasks)

    except Exception as e:
        click.echo(click.style(f"Error listing tasks: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('description')
@click.argument('filepath', default=None)
def add(description, filepath):
    """Add a new task."""
    try:
        add_task(filepath, description)
        click.echo(f"✅ Added task: {description}")
    except Exception as e:
        click.echo(click.style(f"Error adding task: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('task_number', type=int)
@click.argument('filepath', default=None)
def done(task_number, filepath):
    """Mark a task as completed."""
    try:
        complete_task(filepath, task_number)
        click.echo(f"✅ Completed task {task_number}")
    except Exception as e:
        click.echo(click.style(f"Error completing task: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--fix', is_flag=True, help='Interactive mode to fix validation errors')
@click.option('--strict', is_flag=True, help='Use strict validation mode')
@click.argument('filepath', default=None)
def validate(fix, strict, filepath):
    """Validate tasks for errors and mark invalid ones."""
    try:
        config = Config(filepath=filepath)
        strict_mode = strict or config.defaults_config.get('strict_mode', False)
        validator = TaskValidator(strict_mode=strict_mode)
        
        # get_tasks already runs validation, this is just for reporting
        tasks = get_tasks(filepath) 
        
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        
        if not invalid_tasks:
            click.echo(click.style("✅ All tasks are valid!", fg='green'))
            return
        
        click.echo(click.style(f"Found {len(invalid_tasks)} invalid tasks:", fg='yellow'))
        
        for task in invalid_tasks:
            click.echo(f"  • {task.description}")
            error_tags = [tag for tag in task.virtual_tags if tag.startswith("@@error(")]
            for error_tag in error_tags:
                error_msg = error_tag[8:-1]
                click.echo(f"    {error_msg}")
        
        if fix:
            click.echo("\n🔧 Interactive fixing mode not yet implemented.\n   Tasks have been marked with @@invalid for manual review.")
        
    except Exception as e:
        click.echo(click.style(f"Error validating tasks: {e}", fg='red'))
        sys.exit(1)




@cli.command()
@click.argument('filepath', default=None)
@click.option('--task-count', default=1000, type=int, help='Number of test tasks to generate')
@click.option('--profile', is_flag=True, help='Run detailed profiling')
def benchmark(filepath, task_count, profile):
    """Run performance benchmarks on the task processing system."""
    import tempfile
    import time
    from otm.core import get_tasks
    
    click.echo(f"🚀 Running performance benchmark with {task_count} tasks...")
    
    # Generate test file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("###---todo---###\n")
        
        # Generate test tasks
        for i in range(task_count):
            complexity = i % 3
            if complexity == 0:
                task = f"Simple task {i} @basic"
            elif complexity == 1:
                task = f"Medium task {i} @work @project{i//10} p:{(i % 3) + 1}"
            else:
                task = f"Complex task {i} @work @urgent p:{(i % 5) + 1} d:2025-12-{(i % 28) + 1:02d} parent:project{i//10}"
            f.write(f"{task}\n")
        
        f.write("###---todo end---###\n")
        f.write("""###---ghosts---###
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
###---default values end---###
###---queries---###
###---queries end---###
###---colors---###
###---colors end---###
""")
        test_file = f.name
    
    try:
        # Benchmark the processing
        start_time = time.time()
        tasks = get_tasks(test_file)
        duration = time.time() - start_time
        
        click.echo(f"✅ Processed {len(tasks)} tasks in {duration:.3f} seconds")
        click.echo(f"📊 Performance: {len(tasks)/duration:.1f} tasks/second")
        
        # Performance assessment
        if duration < 1.0:
            click.echo(click.style("🚀 Excellent performance!", fg='green'))
        elif duration < 3.0:
            click.echo(click.style("✅ Good performance", fg='yellow'))
        else:
            click.echo(click.style("⚠️  Performance may need optimization", fg='red'))
        
        if profile:
            click.echo("\n📈 Detailed profiling (requires cProfile):")
            import cProfile
            import pstats
            from io import StringIO
            
            pr = cProfile.Profile()
            pr.enable()
            get_tasks(test_file)
            pr.disable()
            
            s = StringIO()
            ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
            ps.print_stats(10)  # Top 10 functions
            
            click.echo(s.getvalue())
    
    finally:
        os.unlink(test_file)




@cli.command()
@click.argument('filepath', default=None)
@click.option('--task-count', default=500, type=int, help='Number of test tasks')
def benchmark(filepath, task_count):
    """Run performance benchmark."""
    import tempfile
    import time
    
    click.echo(f"🚀 Running benchmark with {task_count} tasks...")
    
    # Create test file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("###---todo---###\n")
        for i in range(task_count):
            task = f"Benchmark task {i} @test p:{i % 5}"
            f.write(f"{task}\n")
        f.write("###---todo end---###\n")
        f.write("""###---ghosts---###
###---ghosts end---###
###---constructors---###
###---constructors end---###
###---tags---###
###---tags end---###
###---alias---###
###---alias end---###
###---default values---###
###---default values end---###
""")
        test_file = f.name
    
    try:
        start_time = time.time()
        tasks = get_tasks(test_file)
        duration = time.time() - start_time
        
        click.echo(f"✅ Processed {len(tasks)} tasks in {duration:.3f}s")
        click.echo(f"📊 Rate: {len(tasks)/duration:.1f} tasks/second")
        
        if duration < 1.0:
            click.echo(click.style("🚀 Excellent performance!", fg='green'))
        elif duration < 3.0:
            click.echo(click.style("✅ Good performance", fg='yellow'))
        else:
            click.echo(click.style("⚠️  Consider optimization", fg='red'))
    finally:
        os.unlink(test_file)


def main():
    """Main entry point."""
    cli()


if __name__ == '__main__':
    main()
