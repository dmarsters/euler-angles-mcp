#!/bin/bash
# run_tests.sh - Execute all tests for Euler Angles MCP Server

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "=================================="
echo "Euler Angles MCP Server Test Suite"
echo "=================================="
echo

# Check if installed
if ! python -c "import euler_angles_mcp" 2>/dev/null; then
    echo "❌ Package not installed. Run: pip install -e \".[dev]\""
    exit 1
fi

echo "✓ Package installed"
echo

# Run pytest
echo "Running pytest..."
python -m pytest tests/ -v

echo
echo "=================================="
echo "All tests completed successfully!"
echo "=================================="
