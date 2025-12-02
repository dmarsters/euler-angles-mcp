#!/bin/bash
# create_structure.sh - Generate Euler Angles MCP Server directory structure
# Run this first to create all directories and small files

set -e

PROJECT_NAME="euler-angles-mcp"
PROJECT_ROOT="$(pwd)/$PROJECT_NAME"

echo "Creating $PROJECT_NAME structure..."

# Create directory structure
mkdir -p "$PROJECT_ROOT"/{src,tests,docs,examples}
mkdir -p "$PROJECT_ROOT"/src/euler_angles_mcp

# Create __init__.py files
cat > "$PROJECT_ROOT/src/euler_angles_mcp/__init__.py" << 'EOF'
"""
Euler Angles Visual Vocabulary MCP Server

Three-layer architecture for deterministic aerospace orientation enhancement.
"""

from .server import mcp, create_server

__version__ = "0.1.0"
__all__ = ["mcp", "create_server"]
EOF

# Create pyproject.toml
cat > "$PROJECT_ROOT/pyproject.toml" << 'EOF'
[project]
name = "euler-angles-mcp"
version = "0.1.0"
description = "Euler angles visual vocabulary enhancement for image generation prompts"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "fastmcp>=0.2.0",
    "pyyaml>=6.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = "test_*.py"
python_functions = "test_*"
asyncio_mode = "auto"
EOF

# Create README.md stub
cat > "$PROJECT_ROOT/README.md" << 'EOF'
# Euler Angles Visual Vocabulary MCP Server

Enhance image generation prompts with precise 3D orientation vocabulary from aerospace, robotics, and geometric visualization.

## Installation

```bash
pip install -e ".[dev]"
```

## Testing

```bash
./tests/run_tests.sh
```

## Deployment

See [DEPLOY.md](DEPLOY.md) for deployment instructions.

## Documentation

See [docs/](docs/) for complete documentation.
EOF

# Create .gitignore
cat > "$PROJECT_ROOT/.gitignore" << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
ENV/
env/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# Testing
.pytest_cache/
.coverage
htmlcov/

# MCP
*.mcp.log
EOF

# Create tests/__init__.py
touch "$PROJECT_ROOT/tests/__init__.py"

# Create run_tests.sh
cat > "$PROJECT_ROOT/tests/run_tests.sh" << 'EOF'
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
EOF

chmod +x "$PROJECT_ROOT/tests/run_tests.sh"

# Create verify_structure.sh
cat > "$PROJECT_ROOT/verify_structure.sh" << 'EOF'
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
EOF

chmod +x "$PROJECT_ROOT/verify_structure.sh"

# Create example usage file
cat > "$PROJECT_ROOT/examples/basic_usage.py" << 'EOF'
"""
Basic usage examples for Euler Angles MCP Server

These examples show how to interact with the server locally.
"""

from euler_angles_mcp import mcp
import json

def example_basic_enhancement():
    """Basic prompt enhancement."""
    print("Example 1: Basic Enhancement")
    print("-" * 50)
    
    # Get the tool function
    enhance_tool = None
    for tool in mcp.list_tools():
        if tool['name'] == 'enhance_with_euler_angles':
            enhance_tool = tool
            break
    
    print("Tool available:", enhance_tool is not None)
    print()

def example_domain_listing():
    """List available domains."""
    print("Example 2: List Available Domains")
    print("-" * 50)
    
    # Get the tool function
    list_tool = None
    for tool in mcp.list_tools():
        if tool['name'] == 'list_available_domains':
            list_tool = tool
            break
    
    print("Tool available:", list_tool is not None)
    print()

if __name__ == "__main__":
    print("=" * 50)
    print("Euler Angles MCP - Basic Usage Examples")
    print("=" * 50)
    print()
    
    example_basic_enhancement()
    example_domain_listing()
    
    print("=" * 50)
    print("For full examples, see EXAMPLES.md")
    print("=" * 50)
EOF

# Create docs structure
cat > "$PROJECT_ROOT/docs/README.md" << 'EOF'
# Euler Angles MCP Documentation

## Contents

- [Architecture](architecture.md) - Three-layer design
- [Taxonomy](taxonomy.md) - Complete taxonomy reference
- [API Reference](api_reference.md) - All tools and functions
- [Examples](../examples/) - Usage examples

## Quick Links

- [Main README](../README.md)
- [Deployment Guide](../DEPLOY.md)
- [Test Suite](../tests/)
EOF

# Create placeholder docs
touch "$PROJECT_ROOT/docs/architecture.md"
touch "$PROJECT_ROOT/docs/taxonomy.md"
touch "$PROJECT_ROOT/docs/api_reference.md"

echo
echo "=================================="
echo "✓ Structure created successfully!"
echo "=================================="
echo
echo "Created:"
echo "  $PROJECT_ROOT/"
echo
echo "Next steps:"
echo "  1. cd $PROJECT_ROOT"
echo "  2. Copy server.py to src/euler_angles_mcp/"
echo "  3. Copy taxonomy.yaml to src/euler_angles_mcp/"
echo "  4. Copy test files to tests/"
echo "  5. Run: ./verify_structure.sh"
echo "  6. Run: pip install -e \".[dev]\""
echo "  7. Run: ./tests/run_tests.sh"
echo
