# AI slop review

Review generated code from Copilot, Claude Code, Codex or any other tool by tracing what it actually calls and what its assertions can detect.

- **Verify every unfamiliar call.** Find the declaration in the repository or the installed package's types. Run `npm run typecheck`. Reject a guessed fixture, invented page method, empty stub, or type suppression that only makes the check pass.
- **Check what would make the test fail.** After a successful login, assert that inventory loaded. Checking the login title can pass before navigation finishes. For a booking update, compare a fresh GET with the expected payload. Comparing the payload with itself proves nothing. [Login false-pass example](../learnings/2026-10-20-false-pass-and-copied-reporter.md)
- **Review failure paths.** Await Playwright actions and assertions. Let a failed checkout action fail the test. Catch an error only where there is a specific recovery or an optional diagnostic to record. A self-healing suggestion belongs in the report and must preserve the original failure. [Self-heal agent](../src/ai/agents/selfHealAgent.ts)
- **Review the diff for excess.** Remove comments that narrate obvious lines, logs that repeat a step title, duplicate methods, unused types and one-off wrappers inside specs. Keep comments explaining contract details such as the status returned by a successful Booker deletion.
- **Stay within the requested change.** Revert unrelated formatting, copied reporter code and speculative helpers introduced by the patch. Verify claims about passing tests with the actual spec, environment and result.

**Review decision.** For each finding, point to the line and describe the incorrect behavior it permits. A passing lint or type check alone cannot establish that an assertion checks the right outcome.
