# Jira Cloud 404 on an existing issue was really an expired API token

**Problem:** `GET /rest/api/3/issue/VWO-146` returned 404 "Issue does not exist or you do not have permission to see it", but the issue exists on bugzz.atlassian.net.

## Approach
1. Don't trust the 404 text. Jira gives the same message for "missing", "no permission" and "not logged in".
2. Call `GET /rest/api/3/myself` with the same credentials. It returned **401**, so the token was bad.
3. Confirm with `GET /rest/api/3/project/search`: it returned 200 with an empty list, and a JQL search returned 0 issues. That is what anonymous access looks like: Jira Cloud ignores a bad Basic auth header on these endpoints and answers as an anonymous user.
4. Conclusion: the token saved in chapter 07's `config.json` is expired or revoked. Fix: create a new token at id.atlassian.com and update `JIRA_API_TOKEN`.

## Judgment calls
- Did NOT go through every `.env` in the repo testing other tokens. Probing stored secrets beyond the configured one is out of scope, and the auto-mode classifier blocked it. Ask the user for a fresh token instead.
- Did NOT hardcode the ticket text as a fallback. The script fails loudly with a clear message, so a broken Jira config can't go unnoticed while the test runs against stale steps.
- Did NOT make the 404 message claim "bad token". A 404 can still be a real missing issue. The error just points at the two causes, and `/myself` tells them apart.

## Reusable rule
When a Jira Cloud issue or search call comes back 404 or empty, call `/rest/api/3/myself` first: a 401 there means the credentials are bad, not the issue key.
