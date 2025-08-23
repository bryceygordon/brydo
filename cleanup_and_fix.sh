#!/bin/bash
# save as cleanup_and_fix.sh

echo "🧹 Starting Complete Cleanup and Fix"
echo "===================================="

# 1. Create archive and move old files
echo "📦 Archiving old files..."
mkdir -p archive_cleanup

# Move all backup and old files
find . -name "*.orig" -exec mv {} archive_cleanup/ \; 2>/dev/null
find . -name "*.rej" -exec mv {} archive_cleanup/ \; 2>/dev/null
find . -name "*.backup.*" -exec mv {} archive_cleanup/ \; 2>/dev/null
find . -name "*.patch" -exec mv {} archive_cleanup/ \; 2>/dev/null

# Move old scripts (keep only essential ones)
for file in fix_*.py complete_*.py refactor_*.py enhanced_ai_sync.py ai_sync_old.py update_*.py core_update.py; do
    [ -f "$file" ] && mv "$file" archive_cleanup/ 2>/dev/null
done

# Move other temp files
[ -f "temp_update.run" ] && mv temp_update.run archive_cleanup/
[ -f "todo.bak" ] && mv todo.bak archive_cleanup/
[ -f "test_ghost.txt" ] && mv test_ghost.txt archive_cleanup/
[ -d "tests.backup.20250823_024832" ] && mv tests.backup.* archive_cleanup/

echo "✅ Archived old files to archive_cleanup/"

# 2. Fix the processor syntax error
echo "🔧 Fixing processor.py..."
python3 << 'EOF'
import re

with open('src/otm/processor.py', 'r') as f:
    content = f.read()

# Fix the specific line 216 issue - it should be all on one line with \\n for newline
content = re.sub(
    r'rule_str = f"DTSTART:\{from_date\.strftime\([^)]+\)\}[^"]*"',
    'rule_str = f"DTSTART:{from_date.strftime(\'%Y%m%d\')}\\nRRULE:{\';\\'.join(rule_parts)}"',
    content
)

with open('src/otm/processor.py', 'w') as f:
    f.write(content)

print("✅ Fixed processor.py")
EOF

# 3. Verify the fix
echo "🧪 Testing the fix..."
python3 -c "from otm.processor import GhostCreationProcessor; print('✅ Import successful!')" || echo "❌ Still has issues"

# 4. Ensure commit.py is executable
[ -f "commit.py" ] && chmod +x commit.py && echo "✅ commit.py is executable"

echo ""
echo "===================================="
echo "✅ Cleanup and fix complete!"
echo ""
echo "Directory is now clean. Essential files:"
echo "  - src/otm/          (source code)"
echo "  - tests/            (test files)"
echo "  - ai_sync.py        (development tool)"
echo "  - commit.py         (commit script)"
echo "  - ROADMAP.md        (project roadmap)"
echo "  - META_PROMPT.md    (project charter)"
echo ""
echo "Old files archived in: archive_cleanup/"
echo ""
echo "Next steps:"
echo "1. Run: pytest tests/test_ghost_processor.py -xvs"
echo "2. If tests pass, continue with development"
echo "3. If not, check src/otm/processor.py line 216"
