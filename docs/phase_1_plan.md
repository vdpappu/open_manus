# Phase 1: The CodeAct Core - Implementation Plan

## Goal
Terminal-based agent that solves problems by writing and executing Python code.

## Approach Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Code execution | LangGraph tool-calling | Cleaner, production pattern |
| Safety (1.1-1.2) | None (local exec) | Add in 1.3 with Docker |
| CLI formatting | rich | Nice UX from start |
| LLM | Claude via AWS Bedrock | Per DECISIONS.md |

---

## Milestone 1.1: Basic Loop

**Done when:** "Calculate the 10th Fibonacci number" → Agent writes code → Prints 55

### What We Build

```
User input → LangGraph agent → Claude generates code → Tool executes → Result displayed → Loop
```

### Files

```
open_manus/
├── pyproject.toml       # Dependencies
├── src/
│   └── open_manus/
│       ├── __init__.py
│       ├── main.py      # Entry point, REPL loop
│       ├── agent.py     # LangGraph graph definition
│       └── tools.py     # PythonExecute tool
```

### Dependencies

```toml
[project]
dependencies = [
    "langgraph>=0.2.0",
    "langchain-aws>=0.2.0",
    "rich>=13.0.0",
]
```

### Implementation Steps

1. **Create pyproject.toml** with uv setup
2. **Create tools.py** - `PythonExecute` tool that runs code via `exec()`
3. **Create agent.py** - LangGraph ReAct agent with the tool
4. **Create main.py** - REPL loop with rich formatting
5. **Test** - "Calculate Fibonacci 10" → 55

### Tool Definition

```python
# tools.py
from langchain_core.tools import tool

@tool
def python_execute(code: str) -> str:
    """Execute Python code and return the output."""
    # Capture stdout, run exec(), return result
```

### Agent Graph

```python
# agent.py - simplified ReAct pattern
# StateGraph with: agent_node → tool_node → agent_node (loop)
```

---

## Milestone 1.2: Cost Tracking

**Done when:** Every response shows `[Cost: $0.04 | Total: $1.20]`

### Changes

- Add `llm.py` - wrapper around ChatBedrock with token tracking
- Bedrock responses include usage metadata - extract and accumulate
- Display cost after each turn using rich

### Files Added/Modified

```
src/open_manus/
├── llm.py          # NEW - LLM wrapper with cost tracking
├── agent.py        # MODIFY - use wrapped LLM
└── main.py         # MODIFY - display costs
```

### Cost Calculation

```python
# Bedrock Claude pricing (approximate)
INPUT_COST_PER_1K = 0.003   # $3 per 1M input tokens
OUTPUT_COST_PER_1K = 0.015  # $15 per 1M output tokens
```

---

## Milestone 1.3: Docker Sandbox

**Done when:** "List files in the current directory" shows container's filesystem, not host

### Changes

- Add `sandbox.py` - Docker container management
- Replace `exec()` with Docker execution
- Add docker-py dependency
- Handle timeouts, errors, cleanup

### Files Added/Modified

```
src/open_manus/
├── sandbox.py      # NEW - Docker execution
└── tools.py        # MODIFY - use sandbox instead of exec()
```

### Sandbox Interface

```python
class Sandbox:
    def execute(self, code: str, timeout: int = 30) -> ExecutionResult:
        """Run code in Docker container, return stdout/stderr."""
```

### Docker Setup

- Image: `python:3.11-slim`
- No network access (security)
- Memory limit: 512MB
- Timeout: 30 seconds default

---

## Milestone 1.4: Persistent State

**Done when:** Multi-turn conversations work without losing variable state

### Changes

- Keep container alive across turns (don't recreate each execution)
- Session management: start, continue, reset
- Add `/reset` command to clear state

### Implementation Options

**Option A: Persistent Container**
- Start container on session start
- Execute code in same container
- Variables persist naturally
- Clean up on session end

**Option B: State Serialization**
- After each execution, serialize globals
- Before next execution, restore
- More complex, but containers are stateless

**Chosen: Option A** - simpler, Docker handles state naturally

### Session Commands

| Command | Action |
|---------|--------|
| `/reset` | Kill container, start fresh |
| `/quit` | Exit agent |
| `/cost` | Show cumulative cost |

---

## Testing Strategy

### Manual Tests (Milestone Completion)

| Milestone | Test |
|-----------|------|
| 1.1 | "Calculate Fibonacci 10" → 55 |
| 1.2 | Cost displayed after response |
| 1.3 | "List files in current directory" → container files |
| 1.4 | Turn 1: `x = 5`, Turn 2: `print(x)` → 5 |

### Unit Tests (As We Go)

```
tests/
├── test_tools.py       # PythonExecute tool
├── test_sandbox.py     # Docker execution
└── test_llm.py         # Cost tracking
```

---

## Definition of Done - Phase 1

- [ ] Agent answers questions by writing and executing Python
- [ ] Cost tracked and displayed per request and cumulatively
- [ ] Code runs in isolated Docker container
- [ ] Variables persist across turns in a session
- [ ] `/reset` clears state, `/quit` exits
- [ ] Basic tests for each component
