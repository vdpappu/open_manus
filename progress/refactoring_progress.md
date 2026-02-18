# Refactoring Progress

## Status: In Progress 🔧

**Context**: First refactoring session after completing Phase 4. Codebase is at ~1,400 LOC with 3 module-level singletons, config sprawl, and structural debt that will compound in Phase 5.

**Strategy**: Multi-pass refactoring using Rule of Five protocol for quality control.

**Last Updated**: 2026-02-18

---

## Completed So Far

✅ **PASS 1 - A1: Config Management** - COMPLETE
- ✅ Merged phase4 branch into refactoring (browser.py + tests)
- ✅ A1.1: Created config module with Pydantic Settings (5 tests)
- ✅ A1.2: Updated agent.py to use config
- ✅ A1.3: Updated sandbox.py to use config
- ✅ A1.4: Updated browser.py to use config (biggest cleanup - ~20 lines removed)
- ✅ A1.5: Updated main.py and prompts.py to use config
- ✅ Updated test_prompts.py to use config
- ✅ All 58 unit tests passing after completion
- ✅ Total: 6 commits, ~80 LOC changed, 2 new files, ~30 lines duplication removed

---

## Pass 1: Foundation (CRITICAL - Must Do Before Phase 5)

These issues are blocking Phase 5 success and represent systemic architectural debt.

### A1. Config Management ✅ COMPLETE
**Priority**: CRITICAL
**Issue**: Hardcoded values scattered across 5 files
**Impact**: ~80 LOC changed, 2 new files, ~30 lines duplication removed

**Step A1.1: Create Config Module** ✅ COMPLETE
- [x] Create `src/open_manus/core/config.py` with Pydantic Settings
- [x] Add all existing config values to Settings class:
  - [x] LLM settings (model_id, region)
  - [x] Sandbox settings (memory_limit, timeout, image)
  - [x] Browser settings (headless, screenshots, storage_state, timeout)
  - [x] Path settings (workspace_path, screenshots_dir, storage_state_file)
- [x] Add `.env.example` file with all config options documented
- [x] Add comprehensive unit tests (5 tests)
- [x] Commit: "Add centralized config management with Pydantic Settings"

**Step A1.2: Update agent.py** ✅ COMPLETE
- [x] Import get_settings from core.config
- [x] Replace hardcoded model_id with config.model_id
- [x] Replace hardcoded aws_region with config.aws_region
- [x] Replace WORKSPACE_PATH with config.workspace_path
- [x] Replace CHECKPOINT_DB_PATH with config.checkpoint_db_path
- [x] Test: Agent still creates successfully
- [x] Commit: "Refactor agent.py to use centralized config"

**Step A1.3: Update sandbox.py** ✅ COMPLETE
- [x] Replace hardcoded values in `sandbox.py:98-100`
- [x] Update Sandbox class to accept config
- [x] Update tools.py: _sandbox uses config defaults
- [x] Test: Python execution still works (18 sandbox tests + 8 tool tests pass)
- [x] Commit: "Refactor sandbox.py to use centralized config"

**Step A1.4: Update browser.py** ✅ COMPLETE
- [x] Remove hardcoded constants: DEFAULT_TASK_TIMEOUT, WORKSPACE_PATH, SCREENSHOTS_DIR, STORAGE_STATE_FILE
- [x] Replace duplicate env var parsing logic (3 locations)
- [x] Replace hardcoded model_id/region in _get_llm()
- [x] Update BrowserSession to accept config with defaults
- [x] Update all path references to use config properties
- [x] Remove unused 'os' import
- [x] Test: Browser tool still works (3 browser tool tests pass)
- [x] Commit: "Refactor browser.py to use centralized config"

**Step A1.5: Update remaining files** ✅ COMPLETE
- [x] Update main.py to use config paths (WORKSPACE_PATH, THREAD_ID_FILE)
- [x] Update prompts.py to use config paths (WORKSPACE_PATH, SCRATCHPAD_PATH)
- [x] Update test_prompts.py to use config
- [x] Final test: All 58 unit tests pass
- [x] Commit: "Complete A1: Refactor main.py and prompts.py to use config"

**A1 COMPLETE** ✅
- All hardcoded config values replaced with centralized config
- Pydantic Settings with environment variable support
- .env.example for documentation
- Zero regressions (all tests pass)

**Files affected**:
- `src/open_manus/core/config.py` (NEW)
- `src/open_manus/agent.py`
- `src/open_manus/sandbox.py`
- `src/open_manus/browser.py`
- `src/open_manus/main.py`
- `.env.example` (NEW)

---

### A2. Remove Module-Level Singletons ✅/❌
**Priority**: CRITICAL
**Issue**: 3 global singletons making testing impossible and hiding dependencies
**Impact**: ~150 LOC changed, 1 new file

**Tasks**:
- [ ] Create `src/open_manus/agent/context.py` with `AgentContext` class
- [ ] Move `_sandbox` from module-level to AgentContext
- [ ] Move `_checkpointer` from module-level to AgentContext
- [ ] Move `_browser_session` from module-level to AgentContext
- [ ] Add context lifecycle management (`__enter__`, `__exit__`)
- [ ] Update `tools.py` to accept context dependencies
- [ ] Refactor `get_tools()` to `create_tools(sandbox, browser)`
- [ ] Update `agent.py` to use context-based initialization
- [ ] Update `main.py` to use context manager pattern
- [ ] Update all tests to use context fixtures
- [ ] Remove global `_sandbox`, `_checkpointer`, `_browser_session` variables

**Files affected**:
- `src/open_manus/agent/context.py` (NEW)
- `src/open_manus/agent.py`
- `src/open_manus/tools.py`
- `src/open_manus/browser.py`
- `src/open_manus/main.py`
- `tests/conftest.py`

---

### A3. Unified Logging ✅/❌
**Priority**: CRITICAL
**Issue**: Inconsistent logging (stdlib in browser.py, nothing elsewhere) despite structlog in DECISIONS.md
**Impact**: ~40 LOC changed, 1 new file

**Tasks**:
- [ ] Create `src/open_manus/core/logging.py` with structlog setup
- [ ] Configure structlog processors (JSON, timestamps, log levels)
- [ ] Replace `logging.getLogger()` in `browser.py` with structlog
- [ ] Add structured logging to `sandbox.py` (execution events)
- [ ] Add structured logging to `agent.py` (agent lifecycle)
- [ ] Add structured logging to `main.py` (session events)
- [ ] Update all debug/error messages to use structured context
- [ ] Document logging configuration in CLAUDE.md

**Files affected**:
- `src/open_manus/core/logging.py` (NEW)
- `src/open_manus/browser.py`
- `src/open_manus/sandbox.py`
- `src/open_manus/agent.py`
- `src/open_manus/main.py`
- `CLAUDE.md`

---

### A4. Deduplicate Path Constants ✅/❌
**Priority**: HIGH (part of A1)
**Issue**: `WORKSPACE_PATH = Path.cwd() / "workspace"` repeated 4 times
**Impact**: ~10 LOC removed

**Tasks**:
- [ ] Remove `WORKSPACE_PATH` from `agent.py:18`
- [ ] Remove `WORKSPACE_PATH` from `main.py:18`
- [ ] Remove `WORKSPACE_PATH` from `prompts.py:8`
- [ ] Remove `WORKSPACE_PATH` from `browser.py:15`
- [ ] Use `config.workspace_path` everywhere
- [ ] Remove duplicate `SCREENSHOTS_DIR`, `STORAGE_STATE_FILE` constants

**Files affected**:
- All 4 files with duplicated constants (covered by A1)

---

## Pass 2: Code Standards (IMPORTANT)

Code quality improvements per CLAUDE.md standards.

### B1. Split Large Functions ✅/❌
**Priority**: MEDIUM
**Issue**: Functions exceeding 30-line limit
**Impact**: ~100 LOC refactored

**Tasks**:
- [ ] Split `main.py:stream_agent` (75 lines) into:
  - [ ] `stream_agent` (orchestration)
  - [ ] `_handle_message_event` (token streaming)
  - [ ] `_handle_update_event` (tool calls/interrupts)
- [ ] Split `sandbox.py:execute` (41 lines) into smaller methods
- [ ] Split `browser.py:_run_task_async` (70+ lines) into:
  - [ ] `_run_task_async` (main flow)
  - [ ] `_record_task_result` (recording logic)
  - [ ] `_handle_task_error` (error handling)

**Files affected**:
- `src/open_manus/main.py`
- `src/open_manus/sandbox.py`
- `src/open_manus/browser.py`

---

### B2. Complete Type Annotations ✅/❌
**Priority**: MEDIUM
**Issue**: Missing/incomplete type hints
**Impact**: ~30 annotations added

**Tasks**:
- [ ] Fix `get_tools() -> list` to `get_tools() -> list[Tool]`
- [ ] Add return type hints to all functions missing them
- [ ] Add parameter type hints where missing
- [ ] Run `mypy --strict` and fix all errors
- [ ] Document mypy config in `pyproject.toml`

**Files affected**:
- All `.py` files in `src/open_manus/`

---

### B3. Specific Exception Handling ✅/❌
**Priority**: MEDIUM
**Issue**: Bare `except Exception` swallowing errors
**Impact**: ~10 LOC changed

**Tasks**:
- [ ] Fix `prompts.py:273-275` (bare except when reading scratchpad)
- [ ] Fix `sandbox.py:344-346` (bare except in cleanup)
- [ ] Fix `browser.py:200-203` (string-based error detection)
- [ ] Add specific exception types
- [ ] Add logging for caught exceptions

**Files affected**:
- `src/open_manus/prompts.py`
- `src/open_manus/sandbox.py`
- `src/open_manus/browser.py`

---

## Pass 3: Remove AI Slop (CLEANUP)

Remove over-engineering and unnecessary code.

### C1. Simplify Error Handling ✅/❌
**Priority**: LOW
**Issue**: Defensive try/except for internal functions
**Impact**: ~30 LOC removed

**Tasks**:
- [ ] Simplify `tools.py:file_read` (trust internal validation)
- [ ] Simplify `tools.py:file_write` (trust internal validation)
- [ ] Remove redundant error checking already done by called functions
- [ ] Keep error handling only at system boundaries

**Files affected**:
- `src/open_manus/tools.py`

---

### C2. Remove Over-Commenting ✅/❌
**Priority**: LOW
**Issue**: Self-explanatory code with noise comments
**Impact**: ~10 LOC removed

**Tasks**:
- [ ] Review `sandbox.py:52-88` (wrapper script)
- [ ] Remove comments that explain obvious code
- [ ] Keep only non-obvious clarifications

**Files affected**:
- `src/open_manus/sandbox.py`

---

## Pass 4: Architecture Alignment (STRUCTURAL)

Align with DECISIONS.md structure for scalability.

### D1. Module Restructuring ✅/❌
**Priority**: MEDIUM
**Issue**: Flat structure doesn't match DECISIONS.md spec
**Impact**: ~100 import statements updated

**Tasks**:
- [ ] Create directory structure:
  ```
  src/open_manus/
  ├── core/          (config, logging)
  ├── services/      (llm wrapper)
  ├── agent/         (graph, context)
  ├── tools/         (split by tool type)
  ├── sandbox/       (docker.py)
  └── cli/           (repl.py)
  ```
- [ ] Move files to new structure:
  - [ ] `agent.py` → `agent/graph.py`
  - [ ] `context.py` → `agent/context.py` (NEW from A2)
  - [ ] `prompts.py` → `agent/prompts.py`
  - [ ] `sandbox.py` → `sandbox/docker.py`
  - [ ] `main.py` → `cli/repl.py`
  - [ ] `tools.py` → split into `tools/{python,files,bash,control}.py`
  - [ ] `browser.py` → `tools/browser.py`
- [ ] Update all imports across codebase
- [ ] Update `pyproject.toml` entry point
- [ ] Update tests to use new paths

**Files affected**:
- ~15 files moved/renamed
- All files with imports updated

---

### D2. LLM Service Layer ✅/❌
**Priority**: MEDIUM
**Issue**: Direct ChatBedrock usage without cost tracking/observability
**Impact**: ~40 LOC added

**Tasks**:
- [ ] Create `src/open_manus/services/llm.py`
- [ ] Implement `LLMService` class with:
  - [ ] Cost tracking (token counting)
  - [ ] Request/response logging
  - [ ] Retry logic
  - [ ] Shared configuration
- [ ] Use LLMService in both `agent.py` and `browser.py`
- [ ] Remove duplicate model configuration

**Files affected**:
- `src/open_manus/services/llm.py` (NEW)
- `src/open_manus/agent.py`
- `src/open_manus/browser.py`

---

## Pass 5: Polish (OPTIONAL)

Nice-to-have improvements.

### E1. Extract Command Constants ✅/❌
**Priority**: LOW
**Issue**: Hardcoded command strings in welcome message
**Impact**: ~10 LOC refactored

**Tasks**:
- [ ] Create constants for commands (`/quit`, `/new`, `/reset`)
- [ ] Extract command documentation to config or constants
- [ ] Make commands easier to maintain/extend

**Files affected**:
- `src/open_manus/main.py`

---

## Testing Strategy

After each pass:
- [ ] Run `uv run pytest` - ensure all tests pass
- [ ] Run `uv run ruff check .` - ensure no linting errors
- [ ] Run `uv run mypy src/` - ensure type checking passes
- [ ] Manual smoke test: Run agent and complete simple task
- [ ] Commit changes with descriptive message

---

## Summary Metrics

| Pass | Priority | Tasks | LOC Impact | Files Changed | Status |
|------|----------|-------|------------|---------------|--------|
| 1 | CRITICAL | 4 | ~280 | ~15 | ✅ Complete (A1 done) |
| 2 | IMPORTANT | 3 | ~140 | ~8 | ❌ Not Started |
| 3 | CLEANUP | 2 | ~40 | ~3 | ❌ Not Started |
| 4 | STRUCTURAL | 2 | ~140 | ~20 | ❌ Not Started |
| 5 | OPTIONAL | 1 | ~10 | ~1 | ❌ Not Started |
| **Total** | | **12** | **~610** | **~47** | |

---

## Next Steps

1. ✅ ~~Pass 1: Config Management (A1)~~ - COMPLETE!
2. **Start Pass 1: A2** - Remove Module-Level Singletons (most complex refactor)
   - OR skip to Pass 2-3 (Code Standards & Cleanup)
   - OR declare Pass 1 complete and proceed to Phase 5
3. Decision point: Continue refactoring or move to Phase 5?

---

## Notes & Blockers

**2026-02-18 Session Complete:**
- ✅ Successfully merged phase4 into refactoring branch
- ✅ **PASS 1 - A1 Config Management: COMPLETE**
  - A1.1: Config module created with comprehensive tests
  - A1.2: agent.py refactored to use config
  - A1.3: sandbox.py refactored to use config
  - A1.4: browser.py refactored to use config - biggest cleanup!
  - A1.5: main.py and prompts.py refactored to use config
- ✅ All 58 unit tests passing after each step
- ✅ 6 commits, ~80 LOC changed, ~30 lines duplication removed
- 📍 **Next decision**: Continue with A2 (singletons) or move to Phase 5?

**Learnings:**
- Browser.py had the most duplication - removed ~20 lines
- Config defaults work well - no parameters needed for most cases
- Tests caught zero regressions - good coverage!
- Incremental approach with testing after each step worked perfectly
- Following claude-code-best-practices (small steps, verification) was key

*(Track any issues or decisions here as work progresses)*

---

## References

- Initial refactoring analysis in conversation (2026-02-18)
- DECISIONS.md for architecture requirements
- CLAUDE.md for code standards
