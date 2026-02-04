# Phase 4: Browser & External World

## Goal

Add browser automation capabilities using the browser-use library.

## Key Decision

**Use browser-use instead of raw Playwright** (see DECISIONS.md)

Rationale:
- browser-use is purpose-built for LLM agents
- Handles DOM extraction, vision, action selection automatically
- Supports AWS Bedrock via `ChatAWSBedrock`
- Lets us focus on integration rather than low-level browser mechanics

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Our LangGraph Agent                  │
│                                                         │
│  tools: [python_execute, file_read, file_write, bash,  │
│          terminate, ask_human, browser_use]            │
│                           │                             │
│                           ▼                             │
│                    browser_use tool                     │
│                           │                             │
│                           ▼                             │
│              browser-use Agent + Browser                │
│                    (AWS Bedrock)                        │
└─────────────────────────────────────────────────────────┘
```

The `browser_use` tool is a **sub-agent pattern**: our main agent delegates browser tasks to browser-use's specialized agent.

---

## Milestone 4.1: Browser Tool Integration

### Goal
Integrate browser-use as a tool that the agent can invoke for web tasks.

### Tasks
- [ ] Add browser-use dependency
- [ ] Create `browser_use` tool in tools.py
- [ ] Configure browser-use with AWS Bedrock
- [ ] Update prompts to include browser tool guidance
- [ ] Add basic tests
- [ ] Manual test: "Summarize the top post on Hacker News"

### Implementation Notes

**Tool signature:**
```python
@tool
def browser_use(task: str) -> str:
    """Complete a browser task using AI-powered web automation.

    Args:
        task: Description of what to do in the browser
              (e.g., "Go to news.ycombinator.com and get the title of the top post")

    Returns:
        Result of the browser task
    """
```

**browser-use configuration:**
```python
from browser_use import Agent, Browser
from browser_use.llm import ChatAWSBedrock

browser = Browser()
llm = ChatAWSBedrock(
    model="anthropic.claude-3-5-sonnet-20240620-v1:0",
    aws_region="us-west-2"
)

agent = Agent(task=task, llm=llm, browser=browser)
result = await agent.run()
```

### Done When
- Agent can complete: "Summarize the top post on Hacker News"
- Agent navigates to HN, extracts title/link, returns summary

---

## Milestone 4.2: Browser Session Management

### Goal
Manage browser lifecycle efficiently across multiple tasks.

### Tasks
- [ ] Implement browser session reuse within conversation
- [ ] Add browser cleanup on session end
- [ ] Handle browser crashes gracefully
- [ ] Add timeout handling for long-running tasks

### Done When
- Multiple browser tasks in one session reuse the same browser
- Browser is cleaned up properly on /quit or /new
- Stuck browser tasks timeout gracefully

---

## Milestone 4.3: Advanced Browser Capabilities

### Goal
Enable complex browser interactions and multi-step workflows.

### Tasks
- [ ] Enable headless mode configuration
- [ ] Add screenshot capture for debugging
- [ ] Support authentication flows (cookies/storage)
- [ ] Add browser task history/logging

### Done When
- Can run browser in headless mode for CI
- Screenshots captured for debugging failed tasks
- Agent can work with authenticated sessions

---

## Testing Strategy

### Unit Tests (No Browser)
- Tool registration
- Prompt includes browser guidance
- Mock browser-use responses

### Integration Tests (Real Browser)
- Basic navigation: "Go to example.com, return the page title"
- Content extraction: "Get the top 3 HN post titles"
- Form interaction: "Search Google for 'test' and return first result"

### Manual Tests
- "Summarize the top post on Hacker News"
- "Search for 'Python tutorials' on Google and list the first 5 results"
- "Go to weather.com and tell me the temperature in San Francisco"

---

## Dependencies

```toml
# pyproject.toml additions
dependencies = [
    # ... existing deps ...
    "browser-use>=0.1.0",
    "playwright>=1.40.0",  # browser-use dependency
]
```

**Post-install:**
```bash
playwright install chromium
```

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| browser-use API changes | Pin version, add wrapper layer |
| Browser crashes | Timeout + retry logic |
| Rate limiting by websites | Add delays, respect robots.txt |
| CI browser issues | Headless mode, docker support later |

---

## Success Criteria

Phase 4 is complete when:
1. Agent can autonomously complete browser tasks via natural language
2. Browser sessions are managed properly (no zombie processes)
3. Errors are handled gracefully with helpful messages
4. Integration tests pass reliably
