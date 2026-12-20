# Mandatory code review gates for AdvancePlaywrightFramework3x

Apply all five gates to the proposed diff before opening a pull request. They apply to human authors and coding agents, including GitHub Copilot, Claude Code and Codex.

| Gate | Reviewer question |
| --- | --- |
| [Framework patterns](<03_framework patterns.md>) | Does the change belong in the existing spec, fixture, page object, API service or utility? |
| [AI slop review](01_ai-slop.md) | Do the APIs exist, and would the assertion catch the regression described by the test? |
| [Avoid overengineering](04_overengineer.md) | Which current requirement or caller justifies each new abstraction or dependency? |
| [Code security](02_code-security.md) | Where could a credential or sensitive value travel during a successful or failed run? |
| [Ponytail review](05_ponytail_Review.md) | What can be removed while preserving behavior, security, clarity and coverage? |

## Review evidence

Read the diff against the actual PR base and inspect new files. For local changes, include staged and unstaged edits. Record `PASS` or `FAIL` for each gate with a file and line, command result or artifact that supports it. Mark checks you could not run as **unverified** and say why. If a finding needs a fix, name the behavior at risk and the smallest correction. Keep documentation in plain language and avoid em dashes.

Use the commands that exercise the change. These checks support the review. A green command alone cannot decide whether the design is justified or a screenshot exposes a credential.

| Command | What it verifies |
| --- | --- |
| `npm run lint` | The configured Playwright ESLint rules pass across the framework's lint scope. |
| `npm run typecheck` | The TypeScript compiler accepts the framework and Playwright config. |
| `npx playwright test --list --project=chromium` | The runner discovers the expected spec. |
| `npx playwright test src/tests/e2e/e2e-checkout_validFixture.spec.ts --project=chromium` | Runs an example UI journey. Select the affected spec and its intended test environment for the actual review. |
| `npm audit` | Reports known npm advisories for the installed dependency tree. Review the findings when dependencies change. |

The checkout ESLint demonstration intentionally contains violations. Report any resulting failure accurately. Keep the rules enabled when demonstrating or fixing it.
