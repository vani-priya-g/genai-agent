"""
Executor module: Executes plans step-by-step to produce solutions.
"""
import os
from openai import OpenAI
from prompts import EXECUTOR_PROMPT


class Executor:
    """Executes a plan to solve a question with intermediate steps."""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        """
        Initialize the Executor.
        
        Args:
            api_key: OpenAI API key (if None, reads from environment)
            model: OpenAI model to use
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.client = OpenAI(api_key=self.api_key)
    
    def execute_plan(self, question: str, plan: str) -> dict:
        """
        Execute the plan to solve the question.
        
        Args:
            question: The user's question
            plan: The step-by-step plan
            
        Returns:
            Dictionary with 'full_solution' (complete execution) and 'answer' (final answer)
        """
        prompt = EXECUTOR_PROMPT.format(question=question, plan=plan)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a precise execution assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=1000
            )
            
            full_solution = response.choices[0].message.content.strip()
            
            # Extract final answer (look for "Final answer:" or last line)
            answer = self._extract_answer(full_solution)
            
            return {
                "full_solution": full_solution,
                "answer": answer
            }
            
        except Exception as e:
            raise Exception(f"Executor error: {str(e)}")
    
    def _extract_answer(self, solution: str) -> str:
        """Extract the final answer from the solution."""
        lines = solution.strip().split('\n')
        
        # Look for "Final answer:" or similar
        for line in reversed(lines):
            line_lower = line.lower()
            if 'final answer' in line_lower:
                # Extract everything after "final answer:"
                parts = line.split(':', 1)
                if len(parts) > 1:
                    return parts[1].strip()
        
        # Fallback: return last non-empty line
        for line in reversed(lines):
            if line.strip():
                return line.strip()
        
        return "Unable to extract answer"
