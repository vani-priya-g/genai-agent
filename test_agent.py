"""
Test suite for the Multi-Step Reasoning Agent.
Includes easy and tricky test cases to evaluate agent performance.
"""
import os
import json
from dotenv import load_dotenv
from agent import ReasoningAgent


# Test cases
EASY_TESTS = [
    {
        "id": "easy_1",
        "question": "If a train leaves at 14:30 and arrives at 18:05, how long is the journey?",
        "expected_answer_contains": ["3", "35", "hour", "minute"]
    },
    {
        "id": "easy_2",
        "question": "Alice has 3 red apples and twice as many green apples as red. How many apples does she have in total?",
        "expected_answer_contains": ["9"]
    },
    {
        "id": "easy_3",
        "question": "If a book costs $12 and you buy 4 books, how much do you spend in total?",
        "expected_answer_contains": ["48", "$48", "dollars"]
    },
    {
        "id": "easy_4",
        "question": "A rectangle has a length of 8 meters and width of 5 meters. What is its area?",
        "expected_answer_contains": ["40"]
    },
    {
        "id": "easy_5",
        "question": "If it takes 15 minutes to walk to school and you leave at 8:00 AM, what time will you arrive?",
        "expected_answer_contains": ["8:15", "15"]
    },
    {
        "id": "easy_6",
        "question": "John has 20 candies and gives 7 to his friend. How many candies does John have left?",
        "expected_answer_contains": ["13"]
    },
    {
        "id": "easy_7",
        "question": "A car travels 60 kilometers in 1 hour. How far will it travel in 3 hours at the same speed?",
        "expected_answer_contains": ["180"]
    },
    {
        "id": "easy_8",
        "question": "If there are 24 hours in a day, how many hours are in 3 days?",
        "expected_answer_contains": ["72"]
    },
]

TRICKY_TESTS = [
    {
        "id": "tricky_1",
        "question": "A meeting needs 60 minutes. There are free slots: 09:00–09:30, 09:45–10:30, 11:00–12:00. Which slots can fit the meeting?",
        "expected_answer_contains": ["11:00", "12:00"],
        "should_not_contain": ["09:00", "09:30", "09:45"]
    },
    {
        "id": "tricky_2",
        "question": "Bob has twice as many marbles as Alice. Alice has 3 fewer marbles than Charlie. If Charlie has 10 marbles, how many marbles does Bob have?",
        "expected_answer_contains": ["14"],
        "notes": "Multi-step: Charlie=10, Alice=10-3=7, Bob=2*7=14"
    },
    {
        "id": "tricky_3",
        "question": "A train departs at 23:45 and arrives at 01:30 the next day. How long is the journey?",
        "expected_answer_contains": ["1", "45", "hour"],
        "notes": "Crosses midnight boundary"
    },
    {
        "id": "tricky_4",
        "question": "If 5 workers can build a wall in 12 days, how many days will it take 3 workers to build the same wall?",
        "expected_answer_contains": ["20"],
        "notes": "Inverse proportion: 5*12 = 60 worker-days, 60/3 = 20 days"
    },
    {
        "id": "tricky_5",
        "question": "A store offers a 20% discount on a $50 item, then adds 10% tax. What is the final price?",
        "expected_answer_contains": ["44"],
        "notes": "50 * 0.8 = 40, then 40 * 1.1 = 44"
    },
]


class TestRunner:
    """Runs test cases and logs results."""
    
    def __init__(self, agent: ReasoningAgent):
        self.agent = agent
        self.results = []
    
    def run_test(self, test_case: dict) -> dict:
        """Run a single test case."""
        print(f"\n{'='*70}")
        print(f"Test ID: {test_case['id']}")
        print(f"Question: {test_case['question']}")
        print(f"{'='*70}")
        
        # Solve the question
        result = self.agent.solve(test_case['question'])
        
        # Check if answer contains expected strings
        answer_lower = result['answer'].lower()
        expected_found = []
        expected_missing = []
        
        for expected in test_case.get('expected_answer_contains', []):
            if str(expected).lower() in answer_lower:
                expected_found.append(expected)
            else:
                expected_missing.append(expected)
        
        # Check for strings that should NOT be in answer
        should_not_found = []
        for should_not in test_case.get('should_not_contain', []):
            if str(should_not).lower() in answer_lower:
                should_not_found.append(should_not)
        
        # Determine if test passed
        passed = (
            result['status'] == 'success' and
            len(expected_missing) == 0 and
            len(should_not_found) == 0
        )
        
        # Print result
        print(f"\nAnswer: {result['answer']}")
        print(f"Status: {result['status']}")
        print(f"Reasoning: {result['reasoning_visible_to_user']}")
        print(f"\nVerifier Passed: {result['metadata']['checks'][-1].get('passed', False) if result['metadata']['checks'] else 'N/A'}")
        print(f"Retries: {result['metadata']['retries']}")
        
        if expected_found:
            print(f"✓ Found expected: {expected_found}")
        if expected_missing:
            print(f"✗ Missing expected: {expected_missing}")
        if should_not_found:
            print(f"✗ Should not contain: {should_not_found}")
        
        print(f"\n{'TEST PASSED' if passed else 'TEST FAILED'}")
        
        # Store result
        test_result = {
            "test_id": test_case['id'],
            "question": test_case['question'],
            "passed": passed,
            "answer": result['answer'],
            "status": result['status'],
            "retries": result['metadata']['retries'],
            "checks": result['metadata']['checks'],
            "expected_found": expected_found,
            "expected_missing": expected_missing,
            "should_not_found": should_not_found
        }
        
        self.results.append(test_result)
        return test_result
    
    def run_all_tests(self, easy_tests: list, tricky_tests: list):
        """Run all test cases."""
        print("\n" + "="*70)
        print("RUNNING EASY TESTS")
        print("="*70)
        
        for test in easy_tests:
            self.run_test(test)
        
        print("\n" + "="*70)
        print("RUNNING TRICKY TESTS")
        print("="*70)
        
        for test in tricky_tests:
            self.run_test(test)
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary."""
        total = len(self.results)
        passed = sum(1 for r in self.results if r['passed'])
        failed = total - passed
        
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        print(f"Total tests: {total}")
        print(f"Passed: {passed} ({100*passed/total:.1f}%)")
        print(f"Failed: {failed} ({100*failed/total:.1f}%)")
        
        if failed > 0:
            print("\nFailed tests:")
            for r in self.results:
                if not r['passed']:
                    print(f"  - {r['test_id']}: {r['question'][:50]}...")
        
        print("="*70)
        
        # Save results to JSON
        with open('test_results.json', 'w') as f:
            json.dump(self.results, f, indent=2)
        print("\nDetailed results saved to: test_results.json")


def main():
    """Main test runner."""
    # Load environment variables
    load_dotenv()
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY not found in environment.")
        print("Please create a .env file with your API key.")
        return
    
    # Initialize agent
    print("Initializing Reasoning Agent with OpenAI...")
    agent = ReasoningAgent(max_retries=2)
    
    # Run tests
    runner = TestRunner(agent)
    runner.run_all_tests(EASY_TESTS, TRICKY_TESTS)


if __name__ == "__main__":
    main()
