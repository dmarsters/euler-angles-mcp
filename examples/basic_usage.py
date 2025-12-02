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
