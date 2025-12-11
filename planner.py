"""
Planner module: Creates step-by-step plans for solving questions.
"""
import os
from openai import OpenAI
from prompts import PLANNER_PROMPT


class Planner:
    """Generates a step-by-step plan for solving a given question."""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        """
        Initialize the Planner.
        
        Args:
            api_key: OpenAI API key (if None, reads from environment)
            model: OpenAI model to use
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.client = OpenAI(api_key=self.api_key)
    
    def create_plan(self, question: str) -> str:
        """
        Create a step-by-step plan for solving the question.
        
        Args:
            question: The user's question
            
        Returns:
            A numbered plan as a string
        """
        prompt = PLANNER_PROMPT.format(question=question)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful planning assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            plan = response.choices[0].message.content.strip()
            return plan
            
        except Exception as e:
            raise Exception(f"Planner error: {str(e)}")
