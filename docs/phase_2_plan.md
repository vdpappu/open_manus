# Phase 2: Essential Tools - Implementation Plan

## Goal
Give the agent tools to work on real files and projects, transforming it from a "Python calculator" into a "coding assistant."

## Key Changes from Original Plan

| Original Plan | Revised Plan | Reason |
|---------------|--------------|--------|
| Build Tool base class | Skip | LangGraph already provides this |
| Build tool registry | Skip | `get_tools()` is sufficient |
| StrReplaceEditor tool | Skip | Python can do string replacement |
| Reusable code patterns | Added | Makes file tools actually useful |

---

## Milestone 2.1: Workspace + File Tools

**Done when:** Agent creates `/workspace/fib.py` with proper function signature, can run it with different arguments.

### Tasks

1. **Modify sandbox.py** - Mount workspace volume
   - Map `./workspace` on host to `/workspace` in container
   - Create workspace directory if it doesn't exist
   - Files persist after container restart

2. **Add FileRead tool** - Read file contents
   ```python
   @tool
   def file_read(path: str) -> str:
       """Read contents of a file in /workspace."""
   ```

3. **Add FileWrite tool** - Create/overwrite files
   ```python
   @tool
   def file_write(path: str, content: str) -> str:
       """Write content to a file in /workspace."""
   ```

4. **Update prompts.py** - Encourage reusable code
   - Save reusable code to files
   - Write functions with parameters, not hardcoded values
   - Check for existing code before writing new

5. **Security** - Restrict file operations to /workspace
   - Validate paths don't escape workspace
   - No reading/writing outside /workspace

### Files Changed

```
src/open_manus/
├── sandbox.py      # Add workspace volume mount
├── tools.py        # Add FileRead, FileWrite
└── prompts.py      # Add reusable code instructions
```

### Test Cases

- Create a file, verify it appears in ./workspace on host
- Read a file that exists
- Read a file that doesn't exist → error message
- Write to path outside /workspace → blocked

---

## Milestone 2.2: Bash Tool

**Done when:** Agent can run `ls`, `python script.py`, and other shell commands.

### Tasks

1. **Add Bash tool** - Execute shell commands
   ```python
   @tool
   def bash(command: str) -> str:
       """Execute a shell command in /workspace directory."""
   ```

2. **Working directory** - Commands run in /workspace

3. **Capture output** - Return stdout and stderr

4. **Security considerations**
   - Commands run inside Docker (already sandboxed)
   - No network access (already disabled)
   - Consider timeout for long-running commands

### Files Changed

```
src/open_manus/
└── tools.py        # Add Bash tool
```

### Test Cases

- `ls` in workspace shows files
- `python script.py arg` runs script with argument
- Command with error returns stderr
- Long-running command times out

---

## Milestone 2.3: Control Tools

**Done when:** Agent uses Terminate after completing tasks, uses AskHuman when stuck.

### Tasks

1. **Add Terminate tool** - Signal completion
   ```python
   @tool
   def terminate(message: str) -> str:
       """Signal that the task is complete. Use when finished."""
   ```

2. **Add AskHuman tool** - Request input
   ```python
   @tool
   def ask_human(question: str) -> str:
       """Ask the user for clarification or input."""
   ```

3. **Update main.py** - Handle AskHuman
   - When agent calls AskHuman, prompt user for input
   - Return user's response to agent

4. **Update prompts.py** - When to use control tools
   - Use Terminate when task is complete
   - Use AskHuman when requirements unclear or stuck

### Files Changed

```
src/open_manus/
├── tools.py        # Add Terminate, AskHuman
├── main.py         # Handle AskHuman interaction
└── prompts.py      # Add control tool instructions
```

### Test Cases

- Agent uses Terminate after completing a task
- Agent uses AskHuman when given ambiguous request
- AskHuman returns user's input to agent

---

## Updated Prompts (prompts.py)

```python
AGENT_SYSTEM_PROMPT = """You are a helpful AI assistant that can execute Python code and work with files.

## Available Tools

- **python_execute**: Run Python code (variables persist within session)
- **file_read**: Read a file from /workspace
- **file_write**: Write/create a file in /workspace
- **bash**: Run shell commands in /workspace
- **terminate**: Signal that the task is complete
- **ask_human**: Ask the user for clarification

## Code Reusability

When writing code that might be reused:
1. Save it to a file in /workspace with a descriptive name
2. Write functions with clear parameters (not hardcoded values)
3. Include a `if __name__ == "__main__":` block for CLI usage
4. Before writing new code, check if similar code already exists

Example - instead of:
    result = fib(10)
    print(result)

Write to /workspace/fib.py:
    def fib(n):
        if n <= 1:
            return n
        return fib(n-1) + fib(n-2)

    if __name__ == "__main__":
        import sys
        n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
        print(fib(n))

Then run with: bash("python /workspace/fib.py 20")

## Task Completion

- Use **terminate** when the task is fully complete
- Use **ask_human** when requirements are unclear or you're stuck
- Don't keep working if you've achieved the goal

## Important Notes

- Variables in python_execute persist within session but imports/functions don't
- Files in /workspace persist across sessions
- For reusable code, prefer saving to files over in-memory definitions
"""
```

---

## Testing Strategy

### Unit Tests

```
tests/unit/
├── test_tools.py           # Add tests for new tools
└── test_sandbox.py         # Add workspace mount tests
```

### Integration Tests

```
tests/integration/
└── test_agent.py           # Add file creation, bash command tests
```

### Manual Tests

| Milestone | Test |
|-----------|------|
| 2.1 | "Create a reusable fib function" → fib.py in ./workspace |
| 2.2 | "Run fib.py with argument 15" → uses bash |
| 2.3 | "What is 2+2?" → answers, then uses Terminate |

---

## Definition of Done - Phase 2

- [ ] Workspace folder mounted, files persist on host
- [ ] FileRead and FileWrite tools working
- [ ] Bash tool executes shell commands
- [ ] Terminate tool signals completion
- [ ] AskHuman tool gets user input
- [ ] Prompts encourage reusable code patterns
- [ ] All tests passing
- [ ] Agent can create, run, and reuse code files
