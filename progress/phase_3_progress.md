# Phase 3 Progress

## Current Milestone: 3.2 - Persistent Checkpointing

## Status: Complete

---

## Milestone 3.1: Conversation Memory ✅

**Goal:** Store conversation history with checkpointing

### Tasks
- [x] Add MemorySaver checkpointer to agent
- [x] Refactor ask_human to use native `interrupt()`
- [x] Update main.py to handle interrupt flow with `Command(resume=...)`
- [x] Add thread_id tracking for conversation isolation
- [x] Implement token streaming with `stream_mode=["messages", "updates"]`
- [x] Fix streaming to filter tool_use chunks, only show text
- [x] Update prompts to prevent unnecessary tool usage
- [x] Add tests for checkpointing (4 new tests)
- [ ] Add trim_messages (deferred to Phase 5 with compression options)

### Notes

- Interrupt flow: `interrupt()` pauses graph → main.py prompts user → `Command(resume=response)` continues
- Thread ID: Each conversation gets unique UUID, `/clear` generates new thread_id
- Streaming: Dual mode `["messages", "updates"]` for token streaming + tool call display
- Prompt fix: Added "MOST IMPORTANT RULE" section to prevent LLM from wrapping knowledge answers in Python code

---

## Milestone 3.2: Persistent Checkpointing ✅

**Goal:** Conversation survives process restart

### Tasks
- [x] Swap MemorySaver → SqliteSaver
- [x] Persist thread_id to workspace/.thread_id file
- [x] Show session ID on startup
- [x] Update tests for SqliteSaver
- [ ] Manual test: session resume across restarts

### Notes

- Checkpointer: `SqliteSaver` with SQLite DB at `workspace/.checkpoints.db`
- Thread ID persisted to `workspace/.thread_id`
- On startup: loads existing thread_id or creates new one
- `/clear` creates new thread_id and saves to file
- Added `langgraph-checkpoint-sqlite` dependency

### Deferred to Phase 5

- Message history compression (4 options captured in plan)
- trim_messages implementation

---

## Milestone 3.3: Scratchpad Pattern

**Goal:** Agent maintains working document for complex tasks

### Tasks
- [ ] Define scratchpad.md format
- [ ] Update prompts for scratchpad-driven workflow
- [ ] Agent reads scratchpad at task start
- [ ] Agent updates scratchpad after actions

### Notes

*(Not started)*

---

## Learnings

- `interrupt()` requires checkpointer - can't use without it
- LangGraph's `stream_mode` can take multiple modes as a list
- Claude returns content as list of blocks `[{type: "text"}, {type: "tool_use"}]` during streaming
- Prompts matter a lot - LLM will follow instructions literally (wrapping paragraphs in Python)
- SqliteSaver is in separate package: `langgraph-checkpoint-sqlite`
- Original 3.2 (task_state.json) was redundant with persistent checkpointing + 3.3 (scratchpad)

---

## Blockers

*(None currently)*

---

## Test Summary

- 46 unit tests passing
