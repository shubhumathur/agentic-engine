"""Tool registry for managing workflow tools."""

from typing import Callable, Dict

# Type alias for a tool function
# A tool takes the current state dict and returns either:
# - a dict of updates to merge into the state, OR
# - None if it directly mutated the state
ToolFn = Callable[[dict], dict | None]


class ToolRegistry:
    """Registry for storing and retrieving workflow tools."""
    
    def __init__(self) -> None:
        """Initialize an empty tool registry."""
        self._tools: Dict[str, ToolFn] = {}
    
    def register(self, name: str, fn: ToolFn) -> None:
        """
        Register a tool function under a given name.
        
        Args:
            name: The name to register the tool under
            fn: The tool function to register
        """
        self._tools[name] = fn
    
    def get(self, name: str) -> ToolFn:
        """
        Retrieve a registered tool by name.
        
        Args:
            name: The name of the tool to retrieve
            
        Returns:
            The tool function
            
        Raises:
            KeyError: If the tool is not found
        """
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' not found in registry. Available tools: {list(self._tools.keys())}")
        return self._tools[name]
    
    def list_tools(self) -> list[str]:
        """Return a list of all registered tool names."""
        return list(self._tools.keys())

