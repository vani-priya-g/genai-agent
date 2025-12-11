"""
Example usage of the Reasoning Agent.
This demonstrates how to use the agent programmatically.
"""
from agent import ReasoningAgent
import json


def example_usage():
    """Demonstrate basic usage of the reasoning agent."""
    
    # Initialize the agent
    # Note: Make sure GEMINI_API_KEY is set in your .env file
    agent = ReasoningAgent(max_retries=2)
    
    # Example questions
    questions = [
        "If a train leaves at 14:30 and arrives at 18:05, how long is the journey?",
        "Alice has 3 red apples and twice as many green apples as red. How many apples does she have in total?",
        "A meeting needs 60 minutes. There are free slots: 09:00–09:30, 09:45–10:30, 11:00–12:00. Which slots can fit the meeting?"
    ]
    
    print("=" * 70)
    print("Reasoning Agent - Example Usage (Google Gemini)")
    print("=" * 70)
    
    for i, question in enumerate(questions, 1):
        print(f"\n\nExample {i}:")
        print(f"Question: {question}")
        print("\nSolving...\n")
        
        # Solve the question
        result = agent.solve(question)
        
        # Print results
        print(f"Status: {result['status']}")
        print(f"Answer: {result['answer']}")
        print(f"Reasoning: {result['reasoning_visible_to_user']}")
        print(f"Retries: {result['metadata']['retries']}")
        
        # Print verification checks
        if result['metadata']['checks']:
            print(f"\nVerification checks: {len(result['metadata']['checks'])}")
            for check in result['metadata']['checks']:
                status = "✓" if check.get('passed') else "✗"
                print(f"  {status} {check['check_name']}")
        
        print("\n" + "-" * 70)
    
    print("\n\nExample complete!")


if __name__ == "__main__":
    # Note: This requires a valid GEMINI_API_KEY in your .env file
    # Uncomment the line below to run the example:
    # example_usage()
    
    print("Example usage file created.")
    print("To run examples, add your Gemini API key to .env and uncomment the example_usage() call.")
