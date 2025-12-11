#!/usr/bin/env python3
"""
CLI interface for the Multi-Step Reasoning Agent.
Usage: python cli.py
Then type questions interactively, or 'quit' to exit.
"""
import os
import sys
import json
from dotenv import load_dotenv
from agent import ReasoningAgent


def print_banner():
    """Print welcome banner."""
    print("=" * 60)
    print("  Multi-Step Reasoning Agent with Self-Checking")
    print("  Powered by OpenAI")
    print("=" * 60)
    print("Type your question and press Enter.")
    print("Type 'quit' or 'exit' to stop.\n")


def print_result(result: dict, show_metadata: bool = False):
    """Pretty print the result."""
    print("\n" + "─" * 60)
    print(f"Status: {result['status'].upper()}")
    print(f"Answer: {result['answer']}")
    print(f"\nReasoning: {result['reasoning_visible_to_user']}")
    
    if show_metadata:
        print("\n--- Metadata (Debug Info) ---")
        print(f"Retries: {result['metadata']['retries']}")
        print(f"\nPlan:\n{result['metadata']['plan']}")
        print(f"\nChecks performed: {len(result['metadata']['checks'])}")
        for i, check in enumerate(result['metadata']['checks'], 1):
            status = "✓ PASS" if check.get('passed') else "✗ FAIL"
            print(f"  {i}. {check['check_name']}: {status}")
    
    print("─" * 60 + "\n")


def main():
    """Main CLI loop."""
    # Load environment variables
    load_dotenv()
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY not found in environment.")
        print("Please create a .env file with your API key:")
        print("  OPENAI_API_KEY=your_key_here")
        sys.exit(1)
    
    # Initialize agent
    print("Initializing agent...")
    agent = ReasoningAgent()
    
    print_banner()
    
    # Main loop
    while True:
        try:
            # Get user input
            question = input("Question: ").strip()
            
            # Check for exit commands
            if question.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            # Skip empty input
            if not question:
                continue
            
            # Check for special commands
            show_debug = False
            if question.startswith("debug:"):
                show_debug = True
                question = question[6:].strip()
            
            # Solve the question
            print("\nThinking...\n")
            result = agent.solve(question)
            
            # Print result
            print_result(result, show_metadata=show_debug)
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}\n")


if __name__ == "__main__":
    main()
