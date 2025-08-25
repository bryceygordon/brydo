#!/usr/bin/env python3
"""
Generate AI_CONTEXT.md for current project state
"""
import subprocess
import os
from datetime import datetime

def generate_ai_context():
    """Generate comprehensive AI context for the current project state."""
    
    context_lines = []
    
    # Header
    context_lines.append("# AI_CONTEXT.md - Current Project State")
    context_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    context_lines.append("")
    
    # Current Phase
    context_lines.append("## Current Phase: Feature Unit 8.1 - Performance Optimization")
    context_lines.append("")
    context_lines.append("## Current Status: Ready to Begin Performance Work")
    context_lines.append("")
    context_lines.append("**Previous Achievement:** Complete test suite repair - all 98 tests passing")
    context_lines.append("**Next Objective:** Implement performance optimization for 1000+ tasks")
    context_lines.append("")
    
    # Recent Commits
    try:
        git_log = subprocess.run(
            ["git", "log", "-n", "5", '--pretty=format:- %h %s (%cr)'],
            capture_output=True, text=True, cwd="."
        ).stdout.strip()
        context_lines.append("## Recent Commits:")
        context_lines.append("```")
        context_lines.append(git_log)
        context_lines.append("```")
        context_lines.append("")
    except:
        context_lines.append("## Recent Commits: (Could not retrieve git log)")
        context_lines.append("")
    
    # Test Results
    try:
        test_output = subprocess.run(
            ["pytest", "--tb=no", "-v"],
            capture_output=True, text=True, cwd="."
        )
        context_lines.append("## Test Results:")
        context_lines.append("```")
        # Get just the summary line
        output_lines = test_output.stdout.split('\n')
        for line in output_lines:
            if 'passed' in line and ('failed' in line or 'error' in line or line.startswith('=')):
                context_lines.append(line)
                break
        else:
            # Fallback - show last few lines
            context_lines.extend(output_lines[-5:])
        context_lines.append("```")
        context_lines.append("")
    except:
        context_lines.append("## Test Results: (Could not run tests)")
        context_lines.append("")
    
    # Key Source Files - Recently Fixed
    key_files = [
        "src/otm/cli.py",
        "src/otm/query.py", 
        "src/otm/display.py",
        "src/otm/config.py",
        "src/otm/core.py",
        "src/otm/validator.py"
    ]
    
    context_lines.append("## Key Source Files (Recently Fixed):")
    context_lines.append("")
    
    for filepath in key_files:
        if os.path.exists(filepath):
            context_lines.append(f"### {filepath}")
            try:
                with open(filepath, 'r') as f:
                    content = f.read()
                
                # Extract key function/class signatures and docstrings
                lines = content.split('\n')
                in_docstring = False
                docstring_quotes = None
                
                context_lines.append("```python")
                context_lines.append('"""')
                context_lines.append(f'{filepath} - Key structure and recent fixes')
                context_lines.append('"""')
                context_lines.append("")
                
                for i, line in enumerate(lines):
                    stripped = line.strip()
                    
                    # Class or function definition
                    if stripped.startswith(('class ', 'def ', 'async def ')):
                        context_lines.append(line)
                        
                        # Look for docstring in next few lines
                        for j in range(i+1, min(i+6, len(lines))):
                            next_line = lines[j].strip()
                            if next_line.startswith('"""') or next_line.startswith("'''"):
                                # Found docstring start
                                quote_type = next_line[:3]
                                context_lines.append(lines[j])
                                
                                if next_line.count(quote_type) == 2:
                                    # Single line docstring
                                    break
                                else:
                                    # Multi-line docstring
                                    for k in range(j+1, min(j+10, len(lines))):
                                        context_lines.append(lines[k])
                                        if quote_type in lines[k]:
                                            break
                                break
                        context_lines.append("")
                
                context_lines.append("```")
                context_lines.append("")
                
            except Exception as e:
                context_lines.append(f"(Error reading {filepath}: {e})")
                context_lines.append("")
    
    # Current Project Structure
    context_lines.append("## Project Structure:")
    context_lines.append("```")
    try:
        for root, dirs, files in os.walk("src"):
            # Skip __pycache__ and .git
            dirs[:] = [d for d in dirs if not d.startswith(('.', '__pycache__'))]
            level = root.replace("src", "").count(os.sep)
            indent = " " * 2 * level
            context_lines.append(f"{indent}{os.path.basename(root)}/")
            subindent = " " * 2 * (level + 1)
            for file in files:
                if file.endswith('.py'):
                    context_lines.append(f"{subindent}{file}")
    except:
        context_lines.append("(Could not generate structure)")
    
    context_lines.append("```")
    context_lines.append("")
    
    # Next Steps
    context_lines.append("## Next Steps - Performance Optimization (Feature 8.1):")
    context_lines.append("")
    context_lines.append("1. **Create Profiling Suite** (`tests/test_performance.py`)")
    context_lines.append("   - Benchmark current parsing performance")
    context_lines.append("   - Identify bottlenecks in task processing pipeline")
    context_lines.append("   - Test with 1000+ task files")
    context_lines.append("")
    context_lines.append("2. **Optimize Parsing Pipeline** (`src/otm/parser.py`)")
    context_lines.append("   - Implement single-pass parsing algorithm")
    context_lines.append("   - Reduce regex compilation overhead")
    context_lines.append("   - Cache compiled patterns")
    context_lines.append("")
    context_lines.append("3. **Implement Lazy Loading** (`src/otm/core.py`)")
    context_lines.append("   - Load tasks on-demand for large files")
    context_lines.append("   - Implement task streaming for processing")
    context_lines.append("")
    context_lines.append("4. **Add Benchmark Tests**")
    context_lines.append("   - Regression prevention for performance")
    context_lines.append("   - CI integration for performance monitoring")
    context_lines.append("")
    
    # Write the context file
    context_content = '\n'.join(context_lines)
    
    with open('AI_CONTEXT.md', 'w') as f:
        f.write(context_content)
    
    print("✅ Generated AI_CONTEXT.md")
    print(f"📄 Context contains {len(context_lines)} lines")
    print("\n📋 First 500 chars:")
    print(context_content[:500] + "...")
    
    return context_content

if __name__ == "__main__":
    generate_ai_context()
