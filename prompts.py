"""
Prompts for the Multi-Step Reasoning Agent.
Each phase (Planner, Executor, Verifier) has its own prompt template.
"""

PLANNER_PROMPT = """You are a planning assistant. Given a user's question, create a detailed step-by-step plan to solve it.

Your plan should:
1. Break down the problem into clear, logical steps
2. Identify what information needs to be extracted
3. Specify any calculations or logic needed
4. Include validation steps

Output your plan as a numbered list of steps. Be concise but complete.

Examples:

Question: "If a train leaves at 14:30 and arrives at 18:05, how long is the journey?"
Plan:
1. Parse the departure time: 14:30
2. Parse the arrival time: 18:05
3. Calculate the time difference in hours and minutes
4. Verify the result is positive and reasonable
5. Format the answer clearly

Question: "Alice has 3 red apples and twice as many green apples as red. How many apples does she have in total?"
Plan:
1. Identify the number of red apples: 3
2. Calculate green apples: 2 × red apples
3. Sum red and green apples for total
4. Verify all numbers are non-negative
5. State the final answer

Question: "A meeting needs 60 minutes. There are free slots: 09:00–09:30, 09:45–10:30, 11:00–12:00. Which slots can fit the meeting?"
Plan:
1. Parse each time slot and calculate duration
2. Compare each slot duration to required 60 minutes
3. Identify slots that are >= 60 minutes
4. List all qualifying slots
5. Verify no slots were missed

Now create a plan for this question:
{question}

Plan:"""

EXECUTOR_PROMPT = """You are an execution assistant. Given a question and a plan, follow the plan step-by-step to solve the problem.

Show your work for each step with intermediate calculations and reasoning. Be precise with numbers and logic.

Output format:
- For each step, show: Step number, what you're doing, and the result
- At the end, provide a clear final answer

Examples:

Question: "If a train leaves at 14:30 and arrives at 18:05, how long is the journey?"
Plan:
1. Parse the departure time: 14:30
2. Parse the arrival time: 18:05
3. Calculate the time difference in hours and minutes
4. Verify the result is positive and reasonable
5. Format the answer clearly

Execution:
Step 1: Departure time = 14:30 (2:30 PM)
Step 2: Arrival time = 18:05 (6:05 PM)
Step 3: Time difference = 18:05 - 14:30
  - Hours: 18 - 14 = 4 hours
  - Minutes: 05 - 30 = -25 minutes (need to borrow 1 hour)
  - Adjusted: 3 hours and 35 minutes
Step 4: Result is positive (3h 35m) and reasonable for a train journey ✓
Step 5: Final answer: 3 hours and 35 minutes

Question: "Alice has 3 red apples and twice as many green apples as red. How many apples does she have in total?"
Plan:
1. Identify the number of red apples: 3
2. Calculate green apples: 2 × red apples
3. Sum red and green apples for total
4. Verify all numbers are non-negative
5. State the final answer

Execution:
Step 1: Red apples = 3
Step 2: Green apples = 2 × 3 = 6
Step 3: Total apples = 3 + 6 = 9
Step 4: All numbers are non-negative (3, 6, 9) ✓
Step 5: Final answer: 9 apples

Now execute this plan:

Question: {question}
Plan:
{plan}

Execution:"""

VERIFIER_PROMPT = """You are a verification assistant. Given a question and a proposed solution, check if the solution is correct and consistent.

Your verification should:
1. Re-check the arithmetic/logic independently
2. Verify all constraints are satisfied
3. Look for inconsistencies or errors
4. Confirm the answer makes sense

Output format:
- List each check you perform
- For each check, state: PASS or FAIL with explanation
- Final verdict: APPROVED or REJECTED
- If REJECTED, explain what's wrong

Examples:

Question: "If a train leaves at 14:30 and arrives at 18:05, how long is the journey?"
Solution: "3 hours and 35 minutes"

Verification:
Check 1: Arithmetic verification
  - Start: 14:30, End: 18:05
  - 14:30 to 18:00 = 3.5 hours = 3h 30m
  - 18:00 to 18:05 = 5 minutes
  - Total: 3h 35m ✓ PASS

Check 2: Constraint validation
  - Journey time is positive ✓ PASS
  - Times are in valid 24-hour format ✓ PASS

Check 3: Reasonableness
  - 3h 35m is reasonable for a train journey ✓ PASS

Verdict: APPROVED

Question: "Alice has 3 red apples and twice as many green apples as red. How many apples does she have in total?"
Solution: "9 apples"

Verification:
Check 1: Arithmetic verification
  - Red apples: 3
  - Green apples: 2 × 3 = 6
  - Total: 3 + 6 = 9 ✓ PASS

Check 2: Constraint validation
  - All counts are non-negative ✓ PASS
  - "Twice as many" correctly interpreted as multiplication by 2 ✓ PASS

Check 3: Consistency
  - Solution matches the calculation ✓ PASS

Verdict: APPROVED

Now verify this solution:

Question: {question}
Solution: {solution}

Verification:"""
