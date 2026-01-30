"""
MCP Tools Integration for Chatbot
Adds web search and calculator capabilities via MCP protocol
"""

import json
from typing import Dict, Any, List, Optional

# Optional imports
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("Warning: requests not installed. Install with: pip install requests")

try:
    from duckduckgo_search import DDGS
    DDGS_AVAILABLE = True
except ImportError:
    DDGS_AVAILABLE = False
    print("Warning: duckduckgo-search not installed. Install with: pip install duckduckgo-search")


class MCPTool:
    """Base class for MCP tools"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with given parameters"""
        raise NotImplementedError


class CalculatorTool(MCPTool):
    """Calculator tool for mathematical operations"""
    
    def __init__(self):
        super().__init__(
            name="calculator",
            description="Perform mathematical calculations. Supports basic arithmetic and mathematical expressions."
        )
    
    def execute(self, expression: str) -> Dict[str, Any]:
        """
        Evaluate a mathematical expression
        
        Args:
            expression: Mathematical expression to evaluate (e.g., "2 + 2", "sin(45)")
        
        Returns:
            Dict with result or error
        """
        try:
            # Use safe evaluation
            import math
            
            # Allowed names for evaluation
            allowed_names = {
                'abs': abs, 'round': round, 'min': min, 'max': max,
                'sum': sum, 'pow': pow,
                'sqrt': math.sqrt, 'sin': math.sin, 'cos': math.cos,
                'tan': math.tan, 'log': math.log, 'log10': math.log10,
                'exp': math.exp, 'pi': math.pi, 'e': math.e
            }
            
            result = eval(expression, {"__builtins__": {}}, allowed_names)
            
            return {
                "success": True,
                "result": result,
                "expression": expression
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "expression": expression
            }


class WebSearchTool(MCPTool):
    """Web search tool using DuckDuckGo"""
    
    def __init__(self):
        super().__init__(
            name="web_search",
            description="Search the web for information using DuckDuckGo"
        )
        
        if not DDGS_AVAILABLE:
            raise ImportError("duckduckgo-search is required. Install with: pip install duckduckgo-search")
    
    def execute(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """
        Search the web for information
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
        
        Returns:
            Dict with search results or error
        """
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
            
            formatted_results = []
            for result in results:
                formatted_results.append({
                    "title": result.get("title", ""),
                    "url": result.get("href", ""),
                    "snippet": result.get("body", "")
                })
            
            return {
                "success": True,
                "query": query,
                "results": formatted_results,
                "count": len(formatted_results)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "query": query
            }


class WeatherTool(MCPTool):
    """Weather information tool"""
    
    def __init__(self):
        super().__init__(
            name="weather",
            description="Get current weather information for a location"
        )
        
        if not REQUESTS_AVAILABLE:
            raise ImportError("requests is required. Install with: pip install requests")
    
    def execute(self, location: str) -> Dict[str, Any]:
        """
        Get weather information for a location
        
        Args:
            location: Location name (city, country)
        
        Returns:
            Dict with weather data or error
        """
        try:
            # Using wttr.in free weather API
            url = f"https://wttr.in/{location}?format=j1"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            current = data['current_condition'][0]
            
            return {
                "success": True,
                "location": location,
                "temperature_c": current['temp_C'],
                "temperature_f": current['temp_F'],
                "condition": current['weatherDesc'][0]['value'],
                "humidity": current['humidity'],
                "wind_speed_kmh": current['windspeedKmph']
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "location": location
            }


class MCPToolManager:
    """Manages MCP tools for the chatbot"""
    
    def __init__(self):
        self.tools: Dict[str, MCPTool] = {}
        self.register_default_tools()
    
    def register_default_tools(self):
        """Register default tools"""
        # Always register calculator
        self.register_tool(CalculatorTool())
        
        # Register web search if available
        if DDGS_AVAILABLE:
            try:
                self.register_tool(WebSearchTool())
            except Exception as e:
                print(f"Could not register web search tool: {e}")
        
        # Register weather if available
        if REQUESTS_AVAILABLE:
            try:
                self.register_tool(WeatherTool())
            except Exception as e:
                print(f"Could not register weather tool: {e}")
    
    def register_tool(self, tool: MCPTool):
        """Register a new tool"""
        self.tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Optional[MCPTool]:
        """Get a tool by name"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[Dict[str, str]]:
        """List all available tools"""
        return [
            {"name": tool.name, "description": tool.description}
            for tool in self.tools.values()
        ]
    
    def execute_tool(self, name: str, **kwargs) -> Dict[str, Any]:
        """Execute a tool by name"""
        tool = self.get_tool(name)
        if not tool:
            return {
                "success": False,
                "error": f"Tool '{name}' not found"
            }
        
        return tool.execute(**kwargs)
    
    def get_tools_prompt(self) -> str:
        """Get a prompt describing available tools for the AI"""
        tools_desc = []
        for tool in self.tools.values():
            tools_desc.append(f"- {tool.name}: {tool.description}")
        
        return f"""You have access to the following tools:

{chr(10).join(tools_desc)}

To use a tool, format your response with a tool call like this:
<tool_call>
{{"tool": "tool_name", "parameters": {{"param1": "value1"}}}}
</tool_call>

After receiving the tool result, continue your response naturally incorporating the information."""


def parse_tool_calls(text: str) -> List[Dict[str, Any]]:
    """Parse tool calls from assistant response"""
    tool_calls = []
    
    # Find all tool call tags
    import re
    pattern = r'<tool_call>(.*?)</tool_call>'
    matches = re.findall(pattern, text, re.DOTALL)
    
    for match in matches:
        try:
            tool_call = json.loads(match.strip())
            tool_calls.append(tool_call)
        except json.JSONDecodeError:
            continue
    
    return tool_calls


# Example usage
if __name__ == "__main__":
    manager = MCPToolManager()
    
    print("Available tools:")
    for tool in manager.list_tools():
        print(f"  - {tool['name']}: {tool['description']}")
    
    print("\n" + "="*60)
    print("Testing Calculator Tool:")
    result = manager.execute_tool("calculator", expression="2 + 2 * 3")
    print(json.dumps(result, indent=2))
    
    if "web_search" in manager.tools:
        print("\n" + "="*60)
        print("Testing Web Search Tool:")
        result = manager.execute_tool("web_search", query="Python programming", max_results=3)
        print(json.dumps(result, indent=2))
    
    if "weather" in manager.tools:
        print("\n" + "="*60)
        print("Testing Weather Tool:")
        result = manager.execute_tool("weather", location="London")
        print(json.dumps(result, indent=2))