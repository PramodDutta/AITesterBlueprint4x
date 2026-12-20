# Code security

Trace sensitive data from configuration through the test, its artifacts and any external service it calls.

- **Credentials.** Keep passwords, tokens and provider keys in local environment variables or CI secrets. Use `requireEnv` for required secrets and keep `.env.example` limited to variable names and harmless placeholders. An error may identify a missing variable by name. [Environment helpers](../src/config/env.ts)
- **Files.** Keep local env files, browser authentication state and generated artifacts out of version control. When adding a sensitive path, check its ignore rule with `git check-ignore -v <path>` and check whether it is already tracked with `git ls-files -- <path>`. Review both results without printing the file contents. [Ignore rules](../.gitignore)
- **Reports.** The runner captures traces, video and screenshots. Review success and failure paths for secrets in form fields, URLs, headers, response bodies, logs and attachments. Use synthetic data. For a credential-bearing flow, limit capture at the source and inspect a run with a harmless sentinel value before sharing artifacts. [Capture settings](../playwright.config.ts)
- **AI access.** Give agents only the fields needed for their task. A locator suggestion may need a selector, role and sanitized error. Strip tokens, query values and personal data from page context before calling a provider. Keep raw environment files, session cookies and unrestricted dumps out of prompts, logs and reports. [Self-heal inputs](../src/ai/agents/selfHealAgent.ts)
- **Dependencies.** Review changes to both npm manifests and run `npm audit` when dependencies change, including development dependencies used by CI. Assess affected versions and usage, then verify any upgrade with the framework checks.

**Review decision.** Block a change that exposes a secret. Revoke or rotate an exposed credential and remove it from affected artifacts. Record the location and remediation without reproducing the value.
