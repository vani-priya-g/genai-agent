# Multi-Step Reasoning Agent with Self-Checking

A Python-based reasoning agent powered by **Google Gemini AI** that solves word problems through planning, execution, and verification phases with automatic self-checking and retry logic.

## Features

- **Three-Phase Architecture**: Planner → Executor → Verifier
- **Self-Checking**: Automatic verification with retry on failure
- **LLM-Powered**: Uses Google Gemini AI for reasoning
- **Structured Output**: Returns JSON with answer, reasoning, and metadata
- **Interactive CLI**: Easy-to-use command-line interface
- **Comprehensive Tests**: 13 test cases covering easy and tricky scenarios

## Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
.\venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

Create a `.env` file in the project root:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

You can copy `.env.example` as a template:
```bash
copy .env.example .env  # Windows
cp .env.example .env    # macOS/Linux
```

## Usage

### Interactive CLI

Run the interactive command-line interface:

```bash
python cli.py
```

Then type your questions:
```
Question: If a train leaves at 14:30 and arrives at 18:05, how long is the journey?
```

**Special Commands:**
- `debug: <question>` - Show detailed metadata (plan, checks, retries)
- `quit` or `exit` - Exit the program

### Programmatic Usage

```python
from agent import ReasoningAgent

# Initialize agent
agent = ReasoningAgent()

# Solve a question
result = agent.solve("Alice has 3 red apples and twice as many green apples. How many total?")

# Access results
print(result['answer'])           # Final answer
print(result['status'])           # 'success' or 'failed'
print(result['reasoning_visible_to_user'])  # User-friendly explanation
print(result['metadata']['retries'])        # Number of retries
```

### Running Tests

Execute the test suite:

```bash
python test_agent.py
```

This runs 13 test cases (8 easy, 5 tricky) and generates `test_results.json` with detailed results.

## Architecture

### Components

1. **Planner** (`planner.py`)
   - Reads user question
   - Generates step-by-step plan
   - Uses structured prompt with examples

2. **Executor** (`executor.py`)
   - Follows plan to solve problem
   - Shows intermediate calculations
   - Extracts final answer

3. **Verifier** (`verifier.py`)
   - Checks solution correctness
   - Validates constraints
   - Returns APPROVED or REJECTED verdict

4. **Agent** (`agent.py`)
   - Orchestrates all phases
   - Implements retry logic (max 2 retries)
   - Formats JSON output

### Prompts

All prompts are defined in `prompts.py`:
- `PLANNER_PROMPT` - Guides plan generation
- `EXECUTOR_PROMPT` - Guides step-by-step execution
- `VERIFIER_PROMPT` - Guides solution verification

Each prompt includes 2-3 examples and clear output format specifications.

## Output Schema

```json
{
  "answer": "<final short answer>",
  "status": "success" | "failed",
  "reasoning_visible_to_user": "<short explanation>",
  "metadata": {
    "plan": "<step-by-step plan>",
    "checks": [
      {
        "check_name": "<string>",
        "passed": true,
        "details": "<string>"
      }
    ],
    "retries": <integer>
  }
}
```

## Test Cases

### Easy Tests (8)
- Time calculations
- Basic arithmetic
- Simple word problems

### Tricky Tests (5)
- Multi-step calculations
- Time crossing midnight
- Inverse proportions
- Sequential discounts and taxes
- Constraint satisfaction (meeting slots)

## Project Structure

```
.
├── agent.py           # Main agent orchestrator
├── planner.py         # Planning phase
├── executor.py        # Execution phase
├── verifier.py        # Verification phase
├── prompts.py         # All LLM prompts
├── cli.py             # Interactive CLI
├── test_agent.py      # Test suite
├── requirements.txt   # Python dependencies
├── .env.example       # API key template
└── README.md          # This file
```

## Requirements

- Python 3.7+
- Google Gemini API key (get one at https://ai.google.dev/)
- Dependencies: `google-generativeai>=0.3.0`, `python-dotenv>=1.0.0`

## Configuration

The agent uses `gemini-2.0-flash-lite-preview-02-05` by default. You can customize:

```python
agent = ReasoningAgent(
    api_key="your_key",                              # Optional, reads from .env
    model="gemini-2.0-flash-lite-preview-02-05",     # Default model
    max_retries=3                                    # Increase retry limit
)
```

## Error Handling

- **Missing API Key**: Clear error message with setup instructions
- **LLM Errors**: Caught and returned in failed status
- **Verification Failures**: Automatic retry up to max_retries
- **Invalid Input**: Graceful handling with error messages

## Notes

- The full chain-of-thought is hidden from users (stored in metadata)
- Users see only the final answer and concise reasoning
- Debug mode in CLI reveals full metadata for troubleshooting
- Test results are saved to `test_results.json` for analysis
