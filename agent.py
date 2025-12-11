"""
Main Reasoning Agent: Orchestrates Planner, Executor, and Verifier.
"""
import os
from typing import Dict, Any
from planner import Planner
from executor import Executor
from verifier import Verifier


class ReasoningAgent:
    """
    Multi-step reasoning agent with self-checking capabilities.
    Orchestrates planning, execution, and verification phases.
    """
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini", max_retries: int = 2):
        """
        Initialize the Reasoning Agent.
        
        Args:
            api_key: OpenAI API key (if None, reads from environment)
            model: OpenAI model to use
            max_retries: Maximum number of retry attempts if verification fails
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.max_retries = max_retries
        
        # Initialize components
        self.planner = Planner(api_key=self.api_key, model=self.model)
        self.executor = Executor(api_key=self.api_key, model=self.model)
        self.verifier = Verifier(api_key=self.api_key, model=self.model)
    
    def solve(self, question: str) -> Dict[str, Any]:
        """
        Solve a question using the multi-step reasoning process.
        
        Args:
            question: The user's question
            
        Returns:
            Dictionary matching the required JSON schema
        """
        retries = 0
        plan = None
        execution_result = None
        verification_result = None
        all_checks = []
        
        try:
            # Phase 1: Planning
            plan = self.planner.create_plan(question)
            
            # Phase 2 & 3: Execute and Verify (with retry logic)
            while retries <= self.max_retries:
                # Execute the plan
                execution_result = self.executor.execute_plan(question, plan)
                
                # Verify the solution
                verification_result = self.verifier.verify_solution(
                    question, 
                    execution_result["full_solution"]
                )
                
                # Store checks from this attempt
                all_checks.extend(verification_result["checks"])
                
                # If approved, we're done
                if verification_result["approved"]:
                    return self._format_success_response(
                        question=question,
                        answer=execution_result["answer"],
                        plan=plan,
                        checks=all_checks,
                        retries=retries,
                        verification_details=verification_result["verification_details"]
                    )
                
                # If not approved and we have retries left, try again
                retries += 1
                if retries <= self.max_retries:
                    # Could optionally refine the plan here
                    continue
            
            # If we exhausted retries, return failure
            return self._format_failure_response(
                question=question,
                plan=plan,
                checks=all_checks,
                retries=retries,
                reason="Verification failed after maximum retries",
                last_attempt=execution_result["answer"] if execution_result else "No answer generated"
            )
            
        except Exception as e:
            # Handle any errors
            return self._format_failure_response(
                question=question,
                plan=plan or "Plan generation failed",
                checks=all_checks,
                retries=retries,
                reason=f"Error: {str(e)}",
                last_attempt="N/A"
            )
    
    def _format_success_response(
        self, 
        question: str, 
        answer: str, 
        plan: str, 
        checks: list, 
        retries: int,
        verification_details: str
    ) -> Dict[str, Any]:
        """Format a successful response."""
        # Create user-friendly reasoning explanation
        reasoning = self._create_user_reasoning(question, answer, verification_details)
        
        return {
            "answer": answer,
            "status": "success",
            "reasoning_visible_to_user": reasoning,
            "metadata": {
                "plan": plan,
                "checks": checks,
                "retries": retries
            }
        }
    
    def _format_failure_response(
        self, 
        question: str, 
        plan: str, 
        checks: list, 
        retries: int,
        reason: str,
        last_attempt: str
    ) -> Dict[str, Any]:
        """Format a failure response."""
        reasoning = f"Unable to solve this question reliably. {reason}"
        
        return {
            "answer": last_attempt,
            "status": "failed",
            "reasoning_visible_to_user": reasoning,
            "metadata": {
                "plan": plan,
                "checks": checks,
                "retries": retries
            }
        }
    
    def _create_user_reasoning(self, question: str, answer: str, verification: str) -> str:
        """
        Create a concise, user-friendly explanation.
        Hides the full chain-of-thought but provides insight.
        """
        # Extract key points from verification
        reasoning_parts = []
        
        # Simple explanation based on question type
        if "time" in question.lower() or ":" in question:
            reasoning_parts.append("Calculated the time difference between the given times.")
        elif "apple" in question.lower() or "total" in question.lower():
            reasoning_parts.append("Identified the quantities and performed the required calculations.")
        elif "slot" in question.lower() or "meeting" in question.lower():
            reasoning_parts.append("Analyzed each time slot and compared durations to requirements.")
        else:
            reasoning_parts.append("Analyzed the problem step-by-step.")
        
        reasoning_parts.append("Verified the calculations and constraints.")
        reasoning_parts.append(f"The answer is: {answer}")
        
        return " ".join(reasoning_parts)
