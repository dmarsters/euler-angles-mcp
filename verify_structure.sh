#!/bin/bash
# verify_structure.sh - Validate Euler Angles MCP Server structure

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Verifying Euler Angles MCP Server structure..."
echo

ERRORS=0

# Check required directories
REQUIRED_DIRS=(
    "src/euler_angles_mcp"
    "tests"
    "docs"
    "examples"
)

for dir in "${REQUIRED_DIRS[@]}"; do
    if [ -d "$PROJECT_ROOT/$dir" ]; then
        echo "✓ $dir/"
    else
        echo "✗ MISSING: $dir/"
        ((ERRORS++))
    fi
done

echo

# Check required files
REQUIRED_FILES=(
    "pyproject.toml"
    "README.md"
    ".gitignore"
    "src/euler_angles_mcp/__init__.py"
    "tests/__init__.py"
    "tests/run_tests.sh"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$PROJECT_ROOT/$file" ]; then
        echo "✓ $file"
    else
        echo "✗ MISSING: $file"
        ((ERRORS++))
    fi
done

echo

# Check for large files that need manual copying
LARGE_FILES=(
    "src/euler_angles_mcp/server.py"
    "src/euler_angles_mcp/taxonomy.yaml"
    "tests/test_server.py"
)

echo "Large files to copy manually:"
for file in "${LARGE_FILES[@]}"; do
    if [ -f "$PROJECT_ROOT/$file" ]; then
        echo "✓ $file (present)"
    else
        echo "⚠ $file (copy manually)"
    fi
done

echo

if [ $ERRORS -eq 0 ]; then
    echo "=================================="
    echo "✓ Structure verification passed!"
    echo "=================================="
    echo
    echo "Next steps:"
    echo "1. Copy large Python files to src/euler_angles_mcp/"
    echo "2. Run: ./verify_structure.sh (to confirm)"
    echo "3. Run: pip install -e \".[dev]\""
    echo "4. Run: ./tests/run_tests.sh"
    exit 0
else
    echo "=================================="
    echo "✗ Structure verification failed!"
    echo "Found $ERRORS error(s)"
    echo "=================================="
    exit 1
fi
