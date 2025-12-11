"""
Verifier module: Checks solutions for correctness and consistency.
"""
import os
from openai import OpenAI
from prompts import VERIFIER_PROMPT


class Verifier:
    """Verifies solutions and determines if they should be approved or rejected."""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        """
        Initialize the Verifier.
        
        Args:
            api_key: OpenAI API key (if None, reads from environment)
            model: OpenAI model to use
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.client = OpenAI(api_key=self.api_key)
    
    def verify_solution(self, question: str, solution: str) -> dict:
        """
        Verify if the solution is correct.
        
        Args:
            question: The user's question
            solution: The proposed solution (full execution text)
            
        Returns:
            Dictionary with:
                - 'approved': bool
                - 'verification_details': str (full verification text)
                - 'checks': list of check results
        """
        prompt = VERIFIER_PROMPT.format(question=question, solution=solution)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a thorough verification assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=800
            )
            
            verification_text = response.choices[0].message.content.strip()
            
            # Determine if approved
            approved = self._is_approved(verification_text)
            
            # Extract individual checks
            checks = self._extract_checks(verification_text)
            
            return {
                "approved": approved,
                "verification_details": verification_text,
                "checks": checks
            }
            
        except Exception as e:
            raise Exception(f"Verifier error: {str(e)}")
    
    def _is_approved(self, verification_text: str) -> bool:
        """Determine if the solution was approved."""
        text_lower = verification_text.lower()
        
        # Look for verdict
        if "verdict: approved" in text_lower or "verdict:approved" in text_lower:
            return True
        if "verdict: rejected" in text_lower or "verdict:rejected" in text_lower:
            return False
        
        # Fallback: check for more PASS than FAIL
        pass_count = text_lower.count("pass")
        fail_count = text_lower.count("fail")
        
        return pass_count > fail_count
    
    def _extract_checks(self, verification_text: str) -> list:
        """Extract individual checks from verification text."""
        checks = []
        lines = verification_text.split('\n')
        
        current_check = None
        for line in lines:
            line_stripped = line.strip()
            
            # Look for check headers (e.g., "Check 1:", "Check 2:")
            if line_stripped.lower().startswith('check '):
                if current_check:
                    checks.append(current_check)
                
                # Extract check name
                check_name = line_stripped.split(':', 1)[0] if ':' in line_stripped else line_stripped
                current_check = {
                    "check_name": check_name,
                    "passed": None,
                    "details": ""
                }
            elif current_check:
                # Add to current check details
                current_check["details"] += line_stripped + " "
                
                # Check for PASS/FAIL
                if "pass" in line_stripped.lower() and current_check["passed"] is None:
                    current_check["passed"] = True
                elif "fail" in line_stripped.lower() and current_check["passed"] is None:
                    current_check["passed"] = False
        
        # Add last check
        if current_check:
            checks.append(current_check)
        
        # Clean up details
        for check in checks:
            check["details"] = check["details"].strip()
        
        return checks
