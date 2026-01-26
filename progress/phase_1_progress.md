# Phase 1 Progress

## Current Milestone: 1.4 - Persistent State

## Status: In Progress

---

## Milestone 1.1: Basic Loop ✅

**Goal:** "Calculate Fibonacci 10" → Agent writes code → Prints 55

### Tasks
- [x] Create pyproject.toml with dependencies
- [x] Create src/open_manus/__init__.py
- [x] Create tools.py with PythonExecute tool
- [x] Create agent.py with LangGraph graph
- [x] Create main.py with REPL loop
- [x] Test: Fibonacci 10 → 55
- [x] Set up test infrastructure (unit + integration tests)

### Notes

- Used LangGraph's `create_react_agent` for clean ReAct pattern
- Bedrock requires cross-region inference profile for Claude Sonnet 4.5: `us.anthropic.claude-sonnet-4-5-20250929-v1:0`
- Tool captures stdout/stderr via StringIO redirection
- rich library used for CLI formatting
- Fixed scoping bug: recursive functions need same dict for globals/locals in `exec()`
- Tests added: 10 unit tests, 4 integration tests - all passing
- Added in-session conversation memory (agent remembers within session, lost on exit)
- Added `/clear` command to reset conversation

---

## Milestone 1.2: Cost Tracking ⏭️ (Skipped)

**Goal:** Every response shows cost

### Tasks
- [ ] Create llm.py with cost tracking wrapper
- [ ] Extract token usage from Bedrock response
- [ ] Display per-request and cumulative cost
- [ ] Test: Cost displays after each response

### Notes

- Skipped for now, will revisit later

---

## Milestone 1.3: Docker Sandbox ✅

**Goal:** Code executes in container, not host

### Tasks
- [x] Add docker-py dependency
- [x] Create sandbox.py with Docker execution
- [x] Update tools.py to use sandbox
- [x] Handle timeouts and cleanup
- [x] Test: "List files" shows container filesystem

### Notes

- Created `sandbox.py` with `Sandbox` class and `ExecutionResult` dataclass
- Container settings: `python:3.11-slim`, no network, 512MB memory, 30s timeout
- Fresh container per execution (persistence comes in 1.4)
- Added `_get_docker_client()` helper to handle Mac Docker Desktop socket location (`~/.docker/run/docker.sock`)
- 13 sandbox tests + 10 tool tests = 23 unit tests passing
- Tests skip gracefully when Docker not available

---

## Milestone 1.4: Persistent State

**Goal:** Variables persist across turns

### Tasks
- [ ] Keep container alive across turns
- [ ] Add /reset command
- [ ] Add /quit command (already exists)
- [ ] Test: x=5 then print(x) works

### Notes

---

## Learnings

- Mac Docker Desktop uses `~/.docker/run/docker.sock` not `/var/run/docker.sock`
- `docker.from_env()` doesn't auto-detect Mac socket; need explicit path

---

## Blockers

*(None currently)*
