"""
Tool definitions and registry for the AI agent.
Tools are functions that the agent can call to accomplish tasks.
"""

from typing import Callable, Dict, Any, List
from dataclasses import dataclass
import json


@dataclass
class Tool:
    """Definition of a tool the agent can use"""
    name: str
    description: str
    parameters: Dict[str, Any]
    func: Callable
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for LLM consumption"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }


class ToolRegistry:
    """Registry of available tools"""
    
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
    
    def register(self, name: str, description: str, parameters: Dict[str, Any]):
        """
        Decorator to register a tool function.
        
        Args:
            name: Tool name (used to invoke it)
            description: What the tool does
            parameters: Schema of parameters (tool accepts them as kwargs)
        """
        def decorator(func: Callable) -> Callable:
            self.tools[name] = Tool(
                name=name,
                description=description,
                parameters=parameters,
                func=func,
            )
            return func
        return decorator
    
    def execute(self, tool_name: str, **kwargs) -> Any:
        """
        Execute a tool by name.
        
        Args:
            tool_name: Name of the tool to execute
            **kwargs: Tool parameters
            
        Returns:
            Tool execution result
            
        Raises:
            ValueError: If tool doesn't exist
        """
        if tool_name not in self.tools:
            raise ValueError(f"Unknown tool: {tool_name}. Available: {list(self.tools.keys())}")
        
        try:
            return self.tools[tool_name].func(**kwargs)
        except Exception as e:
            return f"Error executing {tool_name}: {str(e)}"
    
    def get_tools_for_prompt(self) -> List[Dict[str, Any]]:
        """Get tool definitions formatted for LLM"""
        return [tool.to_dict() for tool in self.tools.values()]
    
    def list_tools(self) -> List[str]:
        """List all available tool names"""
        return list(self.tools.keys())


# Create global registry
registry = ToolRegistry()


# Example tools (demonstrate different operations)

@registry.register(
    name="calculator",
    description="Performs basic math operations",
    parameters={
        "type": "object",
        "properties": {
            "operation": {
                "type": "string",
                "enum": ["add", "subtract", "multiply", "divide"],
                "description": "The math operation to perform"
            },
            "a": {"type": "number", "description": "First number"},
            "b": {"type": "number", "description": "Second number"},
        },
        "required": ["operation", "a", "b"]
    }
)
def calculator(operation: str, a: float, b: float) -> float:
    """Perform math operations"""
    ops = {
        "add": lambda x, y: x + y,
        "subtract": lambda x, y: x - y,
        "multiply": lambda x, y: x * y,
        "divide": lambda x, y: x / y if y != 0 else float('inf'),
    }
    
    if operation not in ops:
        raise ValueError(f"Unknown operation: {operation}")
    
    result = ops[operation](a, b)
    return result


@registry.register(
    name="get_weather",
    description="Simulates getting weather data for a location",
    parameters={
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "City name or location"
            },
        },
        "required": ["location"]
    }
)
def get_weather(location: str) -> str:
    """Get weather for a location (mock implementation)"""
    # In a real app, this would call a weather API
    weather_data = {
        "New York": "Cloudy, 45°F",
        "San Francisco": "Clear, 62°F",
        "London": "Rainy, 48°F",
        "Tokyo": "Sunny, 68°F",
    }
    
    if location in weather_data:
        return f"Weather in {location}: {weather_data[location]}"
    else:
        return f"Weather data not available for {location}"


@registry.register(
    name="search_knowledge_base",
    description="Search a knowledge base for information",
    parameters={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search query"
            },
        },
        "required": ["query"]
    }
)
def search_knowledge_base(query: str) -> str:
    """Search knowledge base (mock implementation)"""
    # In a real app, this would search a database or vector store
    knowledge = {
        "python": "Python is a high-level programming language",
        "agent": "An AI agent is an autonomous system that takes actions",
        "tool": "Tools extend agent capabilities",
    }
    
    query_lower = query.lower()
    for key, value in knowledge.items():
        if key in query_lower:
            return value
    
    return f"No information found for: {query}"
