# Phase 2 Progress

## Current Milestone: 2.1 - Workspace + File Tools

## Status: Not Started

---

## Milestone 2.1: Workspace + File Tools

**Goal:** Mount workspace, add file tools, enable reusable code patterns

### Tasks
- [ ] Modify sandbox.py to mount ./workspace volume
- [ ] Create workspace directory if not exists
- [ ] Add FileRead tool
- [ ] Add FileWrite tool
- [ ] Add path validation (restrict to /workspace)
- [ ] Update prompts.py with reusable code instructions
- [ ] Add unit tests for file tools
- [ ] Test: Create fib.py, run with different arguments

### Notes

---

## Milestone 2.2: Bash Tool

**Goal:** Execute shell commands inside container

### Tasks
- [ ] Add Bash tool to tools.py
- [ ] Commands run in /workspace directory
- [ ] Capture stdout/stderr
- [ ] Add timeout handling
- [ ] Add unit tests for Bash tool
- [ ] Test: List files, run Python scripts

### Notes

---

## Milestone 2.3: Control Tools

**Goal:** Agent knows when to stop and when to ask for help

### Tasks
- [ ] Add Terminate tool
- [ ] Add AskHuman tool
- [ ] Update main.py to handle AskHuman interaction
- [ ] Update prompts.py with control tool instructions
- [ ] Add tests for control tools
- [ ] Test: Agent uses Terminate after task completion

### Notes

---

## Learnings

*(Capture key insights as you build)*

---

## Blockers

*(Track any blocking issues)*
