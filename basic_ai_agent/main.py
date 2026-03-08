"""
Example usage of the basic AI agent.
Demonstrates how to create and interact with an agent.
"""

from agent import Agent
from llm_provider import create_provider
from tools import registry


def main():
    """Run the agent with example queries"""
    
    # Prefer local Ollama with the Mistral 3B model; fall back to mock if unavailable.
    try:
        llm = create_provider("ollama", base_url="http://localhost:11434", model="mistral-3:3b")
        # Quick health-check call to ensure the local server and model respond.
        try:
            llm.send_message("health check")
        except Exception as e:
            print(f"Warning: unable to reach local Ollama server: {e}. Falling back to mock provider.")
            llm = create_provider("mock")
    except Exception as e:
        print(f"Warning creating Ollama provider: {e}. Using mock provider instead.")
        llm = create_provider("mock")
    
    # Create the agent
    agent = Agent(llm=llm, tools=registry, name="DemoAgent")
    
    print("=" * 60)
    print("Basic AI Agent Demo")
    print("=" * 60)
    print(f"Available tools: {', '.join(registry.list_tools())}")
    print("=" * 60)
    
    # Example queries to demonstrate different tool usage
    example_queries = [
        "What is 7 * 8?",
        "What's the weather in London?",
        "Tell me about agents",
    ]
    
    for query in example_queries:
        print(f"\nUser: {query}")
        print("-" * 40)
        response = agent.query(query)
        print(f"Agent: {response}")
        print()
    
    print("\n" + "=" * 60)
    print("Interactive Mode - Type 'quit' to exit")
    print("=" * 60)
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() == 'quit':
                print("Goodbye!")
                break
            
            if not user_input:
                continue
            
            response = agent.query(user_input)
            print(f"\nAgent: {response}")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
