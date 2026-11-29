# "Event loop is closed" on the second run of a long-lived agent server

**Problem:** In the chapter 17 Jira executor (14), the first ticket of the second run errored in 0.0s with `RuntimeError: Event loop is closed`. The rest of that run passed.

## Approach
1. 0.0s means it failed before any browser or LLM work, so the cause was the environment, not the ticket.
2. It only happened on the *second* run in the same server process. Every run called `asyncio.run(...)` in a new thread, so every run had a brand-new event loop.
3. The DeepSeek chat model is created once at module level. Its async HTTP client keeps pooled connections tied to the loop that first used them. Once run 1's loop closed, run 2's first request used a dead connection.
4. The client threw that connection away after the error, which is why the remaining tickets worked. That made the bug look random.
5. Fix: start one `asyncio.new_event_loop()` with `run_forever` in a daemon thread when the server starts, and schedule every run onto it with `asyncio.run_coroutine_threadsafe(...)`. Version 16 used this pattern from the start.

## Judgment calls
- Did NOT recreate the LLM client per run. It works, but it hides the real rule, and the next shared async resource (Playwright, an MCP session) would break the same way.
- Did NOT retry on `Event loop is closed`. A retry makes the symptom go away and leaves a loop/resource mismatch behind.

## Reusable rule
In a long-running process, never call `asyncio.run()` once per job while async clients live at module level: one loop for the life of the process, with jobs scheduled onto it.
