# Basic AI Agent

A simple, educational AI agent that demonstrates tool-using capabilities, reasoning loops, and flexible LLM integration.

## Architecture

```
┌──────────────────────────────────────┐
│         User Query                   │
└────────────────┬─────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────┐
│      Agent Reasoning Loop            │
│  1. Send prompt to LLM               │
│  2. Check for tool call              │
│  3. Execute tool if needed           │
│  4. Add result to history            │
│  5. Repeat until answer found        │
└────────────────┬─────────────────────┘
                 │
         ┌───────┴──────────┬────────────┐
         ▼                  ▼            ▼
    ┌────────┐         ┌────────┐   ┌────────┐
    │ OpenAI │         │ Ollama │   │ Mock   │
    │   LLM  │         │  LLM   │   │Provider│
    └────────┘         └────────┘   └────────┘
         │
    ┌────┴────────┬──────────┬───────────┐
    ▼             ▼          ▼           ▼
┌────────┐ ┌──────────┐ ┌──────────┐ ┌──────┐
│Calc    │ │Weather   │ │Knowledge │ │Your  │
│        │ │          │ │ Search   │ │Tools │
└────────┘ └──────────┘ └──────────┘ └──────┘
         │
         ▼
    Final Response
```

## Components

### 1. **llm_provider.py**
Abstraction layer for different LLM backends:
- `LLMProvider` - Base abstract class
- `OpenAIProvider` - Uses OpenAI API
- `OllamaProvider` - Uses local Ollama
- `MockProvider` - Mock responses (for testing)
- `create_provider()` - Factory function

### 2. **tools.py**
Tool registry system:
- `Tool` - Dataclass representing a tool
- `ToolRegistry` - Manages available tools
- `@registry.register()` - Decorator to add tools
- Example tools: calculator, get_weather, search_knowledge_base

### 3. **agent.py**
Main agent implementation:
- `Agent` - The reasoning loop
- Conversation history tracking
- Tool call parsing
- Error handling

### 4. **main.py**
Example usage and interactive mode

## How It Works

1. **User Input** → Agent receives a question
2. **LLM Processing** → Asks LLM if it needs to use any tools
3. **Tool Execution** → If needed, calls the appropriate tool
4. **Result Integration** → Adds tool results to context
5. **Reasoning Loop** → Repeats until LLM decides it has the answer
6. **Response** → Returns the final answer to user

## Usage

### Basic Setup

```python
from agent import Agent
from llm_provider import create_provider
from tools import registry

# Create an LLM provider
llm = create_provider("mock")  # or "openai", "ollama"

# Create agent
agent = Agent(llm=llm, tools=registry, name="MyAgent")

# Query the agent
response = agent.query("What is 5 + 3?")
print(response)
```

### Using Different LLM Providers

**Mock (for testing, no API needed):**
```python
llm = create_provider("mock")
```

**OpenAI:**
```python
llm = create_provider("openai", api_key="sk-...")
```

**Ollama (local):**
```python
llm = create_provider("ollama", base_url="http://localhost:11434", model="mistral")
```

### Adding Your Own Tools

```python
from tools import registry

@registry.register(
    name="my_tool",
    description="Does something useful",
    parameters={
        "type": "object",
        "properties": {
            "input": {"type": "string", "description": "Input parameter"}
        },
        "required": ["input"]
    }
)
def my_tool(input: str) -> str:
    """Implementation of my tool"""
    return f"Processed: {input}"
```

## Running the Demo

```bash
cd basic_ai_agent

# Install dependencies
pip install -r requirements.txt

# Run the agent
python main.py
```

## Key Features

✅ **Flexible LLM Integration** - Swap between OpenAI, Ollama, or mock
✅ **Tool Registry** - Easy to add new tools
✅ **Conversation History** - Maintains context across queries
✅ **Error Handling** - Graceful failure modes
✅ **Reasoning Loop** - Iterates until answer is found
✅ **Verbose Logging** - See agent's decision process
✅ **Easy to Extend** - Clean, modular architecture

## Configuration

### Agent Settings
```python
agent.max_iterations = 5      # Max tool calls per query
agent.verbose = True          # Show reasoning steps
agent.reset_history()         # Clear conversation
```

## Limitations & Improvements

Current limitations:
- Simple JSON parsing for tool calls (could use structured output)
- No memory persistence
- Mock tools are basic examples
- Limited error recovery

Potential improvements:
- Add vector database for knowledge retrieval
- Implement memory persistence with SQLite
- Support for multi-agent coordination
- Add more sophisticated tool calling mechanism
- Implement multi-turn complex reasoning
- Add logging to file
-Timeout handling for long-running tools

## Educational Value

This agent demonstrates:
- **Abstraction** - LLM provider pattern
- **Design Patterns** - Registry pattern for tools
- **Error Handling** - Graceful degradation
- **Conversation Flow** - Context management
- **Prompt Engineering** - System prompts with tool info
