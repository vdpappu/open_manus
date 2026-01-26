# Phase 2 Progress

## Current Milestone: 2.3 - Control Tools

## Status: Complete

---

## Milestone 2.1: Workspace + File Tools ✅

**Goal:** Mount workspace, add file tools, enable reusable code patterns

### Tasks
- [x] Modify sandbox.py to mount ./workspace volume
- [x] Create workspace directory if not exists
- [x] Add FileRead tool
- [x] Add FileWrite tool
- [x] Add path validation (restrict to /workspace)
- [x] Add Bash tool (moved from 2.2 - needed for file workflow)
- [x] Update prompts.py with reusable code instructions
- [x] Add unit tests for file tools (11 new tests)
- [x] Test: Create fib.py, run with different arguments

### Notes

- Workspace mounted at `./workspace` on host → `/workspace` in container
- Added `validate_workspace_path()` to prevent path escape attacks
- File tools read/write directly on host filesystem (not via Docker exec)
- Bash tool runs commands inside container with `/workspace` as working dir
- Strong prompt engineering required to enforce file-based code reuse:
  - "CRITICAL RULES" with MUST/NEVER/ALWAYS language
  - Explicit CORRECT vs WRONG examples
  - Decision table for tool selection
  - Step-by-step workflow instructions

### Test Summary
- 39 unit tests passing (11 new for file/bash tools)
- Manual test: fib(10) → creates fib.py, fib(20) → reuses file ✅

---

## Milestone 2.2: Bash Tool ✅

**Goal:** Execute shell commands inside container

**Status:** Completed as part of 2.1 (needed for file workflow)

### Tasks
- [x] Add Bash tool to tools.py
- [x] Commands run in /workspace directory
- [x] Capture stdout/stderr
- [x] Add unit tests for Bash tool

### Notes

- Bash tool was essential for the file-based workflow (running saved scripts)
- Combined with 2.1 since they're tightly coupled

---

## Milestone 2.3: Control Tools ✅

**Goal:** Agent knows when to stop and when to ask for help

### Tasks
- [x] Add Terminate tool
- [x] Add AskHuman tool
- [x] Update main.py to handle AskHuman interaction
- [x] Update prompts.py with control tool instructions
- [x] Add tests for control tools (4 new tests)
- [ ] Test: Agent uses Terminate after task completion (manual testing)

### Notes

- `terminate` tool returns `[TASK COMPLETE] message` marker
- `ask_human` tool returns `[WAITING FOR HUMAN] question` marker
- main.py intercepts ask_human calls and prompts user for input
- User response replaces placeholder, agent continues with actual answer
- Prompts updated with control tool guidance in decision table and dedicated sections
- Implemented `agent.stream()` for real-time tool call feedback (replaces blocking spinner)
- Fixed agent return type: `object` → `CompiledStateGraph`

---

## Learnings

- Prompt engineering is critical for controlling LLM behavior
- Soft suggestions don't work - need MUST/NEVER/ALWAYS rules
- Explicit CORRECT vs WRONG examples help enforce patterns
- Decision tables reduce ambiguity
- File-based code reuse requires strong prompt enforcement

---

## Blockers

*(None currently)*

---

## Test Summary

- 43 unit tests passing (4 new for control tools)
- 4 integration tests passing
