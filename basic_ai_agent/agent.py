"""
Basic AI Agent with tool-using capabilities.
Implements a simple reasoning loop that decides when to use tools.
"""

import json
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from llm_provider import LLMProvider
from tools import ToolRegistry


@dataclass
class Message:
    """Represents a message in conversation history"""
    role: str  # "user" or "assistant"
    content: str


class Agent:
    """
    A basic AI agent that can:
    - Reason about problems
    - Use tools to gather information
    - Maintain conversation history
    """
    
    def __init__(self, llm: LLMProvider, tools: ToolRegistry, name: str = "Agent"):
        """
        Initialize the agent.
        
        Args:
            llm: LLM provider instance
            tools: ToolRegistry with available tools
            name: Agent name for logging
        """
        self.llm = llm
        self.tools = tools
        self.name = name
        self.conversation_history: List[Message] = []
        self.max_iterations = 5
        self.verbose = True
    
    def _log(self, message: str):
        """Log a message if verbose mode is on"""
        if self.verbose:
            print(f"[{self.name}] {message}")
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt with tool information"""
        tools_info = self._format_tools_for_prompt()
        
        return f"""You are a helpful AI assistant. You have access to the following tools:

{tools_info}

When you need information, use the appropriate tool by responding with JSON in this format:
{{"tool": "tool_name", "args": {{"param1": "value1", "param2": "value2"}}}}

After a tool result, analyze the information and provide a helpful response.
You can use multiple tools in sequence if needed.
When you have enough information to answer, respond directly without using tools.
"""
    
    def _format_tools_for_prompt(self) -> str:
        """Format tool definitions for the LLM prompt"""
        lines = []
        for tool_name in self.tools.list_tools():
            tool = self.tools.tools[tool_name]
            lines.append(f"- {tool_name}: {tool.description}")
        return "\n".join(lines)
    
    def _parse_tool_call(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Parse a tool call from LLM response.
        Looks for JSON format: {"tool": "name", "args": {...}}
        
        Returns:
            Dict with "tool" and "args" or None if no tool call found
        """
        # Look for JSON in the response
        try:
            # Try to find JSON object in the text
            start = text.find("{")
            end = text.rfind("}") + 1
            
            if start != -1 and end > start:
                json_str = text[start:end]
                data = json.loads(json_str)
                
                if "tool" in data and "args" in data:
                    return data
        except json.JSONDecodeError:
            pass
        
        return None
    
    def _run_reasoning_loop(self, user_input: str) -> str:
        """
        Run the agent reasoning loop.
        
        Args:
            user_input: User's request
            
        Returns:
            Final response from the agent
        """
        self._log(f"Input: {user_input}")
        
        # Add user message to history
        self.conversation_history.append(Message("user", user_input))
        
        system_prompt = self._build_system_prompt()
        
        iteration = 0
        while iteration < self.max_iterations:
            iteration += 1
            self._log(f"Iteration {iteration}")
            
            # Build conversation text for LLM
            msgs_text = "\n".join([
                f"{msg.role.upper()}: {msg.content}"
                for msg in self.conversation_history
            ])
            
            # Get LLM response
            llm_response = self.llm.send_message(msgs_text, system_prompt)
            self._log(f"LLM Response: {llm_response}")
            
            # Check if this is a tool call
            tool_call = self._parse_tool_call(llm_response)
            
            if tool_call:
                tool_name = tool_call["tool"]
                tool_args = tool_call["args"]
                self._log(f"Using tool: {tool_name} with args: {tool_args}")
                
                # Execute the tool
                try:
                    tool_result = self.tools.execute(tool_name, **tool_args)
                    self._log(f"Tool result: {tool_result}")
                except Exception as e:
                    tool_result = f"Error: {str(e)}"
                    self._log(f"Tool error: {str(e)}")
                
                # Add tool result to conversation
                self.conversation_history.append(
                    Message("assistant", f"Tool: {tool_name}\nResult: {tool_result}")
                )
            
            else:
                # No tool call - this is the final response
                self.conversation_history.append(Message("assistant", llm_response))
                return llm_response
        
        # Reached max iterations
        self._log(f"Reached max iterations ({self.max_iterations})")
        return "Sorry, I couldn't find an answer within the iteration limit."
    
    def query(self, user_input: str) -> str:
        """
        Process a user query and return the agent's response.
        
        Args:
            user_input: The user's question or request
            
        Returns:
            The agent's response
        """
        try:
            return self._run_reasoning_loop(user_input)
        except Exception as e:
            self._log(f"Error in reasoning loop: {str(e)}")
            return f"An error occurred: {str(e)}"
    
    def reset_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        self._log("Conversation history cleared")
    
    def get_history(self) -> List[Message]:
        """Get conversation history"""
        return self.conversation_history.copy()
