# Flaky test analyzer: compare builds, and do not rig the flakes

**Problem:** Attach a LangGraph agent to an existing Playwright framework, run it three times, and separate flaky tests from real failures.

## Approach

1. Run the framework once by hand and read its JSON report before writing any agent code. This exposed a `test.only` spec that would have hidden every other test.
2. Read the app under test. TTACart already ignores about 30% of `error_user` clicks, so one flaky test needed no fake randomness.
3. Use one graph node per build in a linear pipeline. Each node deletes the old report, runs Playwright, and saves a small `build_N.json`.
4. Identify a test by file, describe block, title and project. Three files share the title "should complete checkout successfully".
5. Line up each test's results across builds and route it: all passed, all failed, or mixed.
6. When a "flaky" test failed in six builds in a row, repeat it 20 times to measure its real pass rate before calling it luck.

## Judgment calls

- **The flakes do not depend on the build number.** That would look better in a demo, but it is a scripted result, not flakiness.
- **Retries are off.** A retry would hide the failure that the comparison needs.
- **Exit code 1 is not an error.** It means some tests failed. A missing report is the real crash signal.
- **The clone's `.git` was removed.** A nested repository is committed as an empty link, so students would get an empty folder.
- **npm runs with `--ignore-scripts`.** The framework's `prepare` script sets `core.hooksPath`, which would change the parent repository.
- **The dashboard states its limit.** A 50/50 test gives the same result in three builds one time in four.

## Reusable rule

A flaky verdict needs the same code run more than once. A stable verdict from a few runs only means "no change seen yet", so say that in the report.
