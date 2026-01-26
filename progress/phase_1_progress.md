# Phase 1 Progress

## Status: Complete ✅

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

## Milestone 1.2: Docker Sandbox ✅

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
- Added `_get_docker_client()` helper to handle Mac Docker Desktop socket location (`~/.docker/run/docker.sock`)
- Tests skip gracefully when Docker not available

---

## Milestone 1.3: Persistent State ✅

**Goal:** Variables persist across turns within a session

### Tasks
- [x] Keep container alive across turns
- [x] Implement state persistence via pickle serialization
- [x] Add /reset command to clear Python state
- [x] Test: x=5 then print(x) works

### Notes

- Container runs `sleep infinity` and stays alive for the session
- Wrapper script (`/tmp/wrapper.py`) handles state serialization
- State saved to `/tmp/python_state.pkl` in container
- Uses base64 encoding to safely pass code to wrapper script
- Added `reset_sandbox()` and `cleanup_sandbox()` functions
- Container cleaned up on exit via `atexit` and `finally` block

### Known Limitations

- **Functions don't persist** - pickle can't serialize functions
- **Imports don't persist** - pickle can't serialize modules
- Users must redefine functions and reimport modules each execution
- This is documented in tests as expected behavior

---

## Learnings

- Mac Docker Desktop uses `~/.docker/run/docker.sock` not `/var/run/docker.sock`
- `docker.from_env()` doesn't auto-detect Mac socket; need explicit path
- Shell escaping is fragile; use base64 encoding to pass code/scripts to containers
- Pickle can't serialize functions or modules - known limitation
- LLM conversation memory is separate from sandbox state - both need clearing for full reset

---

## Blockers

*(None)*

---

## Test Summary

- 28 unit tests passing
- 4 integration tests passing
- Tests skip gracefully when Docker not available
