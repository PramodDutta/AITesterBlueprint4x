# Chapter 21 · LangGraph with uv

## Set up the chapter

Run these commands from the repository root. `uv sync --locked` creates the
chapter's Python 3.12 environment in `.venv` and installs the versions in `uv.lock`.

```sh
uv --version
cd chapter_21_AI_Agent_LangGraph
uv sync --locked
```

## Verify the installation

Run this from the chapter folder. It imports `StateGraph` and prints the installed
LangGraph version. The initial setup prints `1.3.3`. No API key is needed.

```sh
uv run --locked python -c "from langgraph.graph import StateGraph; from importlib.metadata import version; print(version('langgraph'))"
```

## Run the Hello World graph

From the Chapter 21 folder, run [the Hello World script](test_01_helloworld_langGraph.py) directly with Python.

```sh
uv run --locked python test_01_helloworld_langGraph.py
```

The first line should read

```text
Hello Pramod, your first graph ran.
```

The script then prints the Mermaid code for the graph, showing the path
`__start__ → greet → __end__`.

## Run example 03 in a visible browser

[Example 03](test_03_linear_pipeline_playwright.py) uses the same
`setup → execute → teardown` pipeline as [example 02](test_02_linear_pipeline.py).
It opens Chromium with `headless=False`, visits [VWO](https://app.vwo.com/),
and clicks **Sign in** with both fields empty. The test passes when the
login error appears. It needs internet access and a desktop session, but no
VWO account.

From the Chapter 21 folder, install the locked dependencies and the matching
Chromium browser once.

```sh
uv sync --locked
uv run --locked playwright install chromium --no-shell
```

Run the graph whenever you want to watch the test.

```sh
uv run --locked python test_03_linear_pipeline_playwright.py
```

The browser closes automatically. A successful run prints these updates.

```text
setup     changed -> {'browser': 'chromium'}
execute   changed -> {'status': 'passed'}
teardown  changed -> {'cleaned_up': True}
```

## Run test_05 with real TTA Cart results

From the repository root, enter the chapter folder. Skip this step if you're
already in Chapter 21.

```sh
cd chapter_21_AI_Agent_LangGraph
```

On a fresh checkout, install the dependencies and Chromium once. Skip these
commands if you already set up example 03.

```sh
uv sync --locked
uv run --locked playwright install chromium --no-shell
```

### Run all three tests and the LangGraph workflow

This is the command used for the live run in a visible Chromium window.

```sh
uv run --locked python test_05_Real_TTA_Cart_with_Conditional_Edge.py --headed
```

To run the same workflow without opening a browser window, omit `--headed`.

```sh
uv run --locked python test_05_Real_TTA_Cart_with_Conditional_Edge.py
```

[test_05](test_05_Real_TTA_Cart_with_Conditional_Edge.py) starts the
[Playwright runner](Playwright%20Framework%20Python/run_tests.py) to test
[TTA Cart](https://app.thetestingacademy.com/playwright/ttacart/). It reads
the runner's JSON report and calls `route_by_status` from
[test_04](test_04_Conditonal_Edges.py) once per test. You don't need to run
`test_04` separately.

### Check the results

To see each attempt and any errors from the latest run, use this command.

```sh
cat "Playwright Framework Python/output/playwright/result.json"
```

| Live check | Expected result on the demo site | Console action |
| --- | --- | --- |
| Add a backpack as `standard_user` | Passed on the first try | Slack alert |
| Sort prices low to high as `problem_user` | Failed twice because the prices stay out of order | Jira message with the observed prices |
| Sign in as `performance_glitch_user` | Flaky if login succeeds only on retry | Quarantine notice |

The runner gives login 1.5 seconds on the first attempt and 12 seconds on a
fresh retry. Actual outcomes determine the branches. All notifications are
printed locally. A failed test gives exit code `1` after the actions and Mermaid
diagram have printed.

### Optional Playwright-only run

This command runs the three browser checks and replaces the JSON report.
It skips the LangGraph actions. Set `TTA_CART_URL` to override the default login URL.

```sh
uv run --locked python "Playwright Framework Python/run_tests.py"
```

## Run examples 07, 08 and 09

Examples 07 and 08 need no API key. Example 08 asks a yes or no question, or
you can pass the answer on the command line.

```sh
uv run --locked python test_07_checkpointer_memory.py
uv run --locked python test_08_Human_In_Loop.py yes
```

Example 09 calls an LLM through Groq. Get a free key from
[console.groq.com/keys](https://console.groq.com/keys) and add it to `.env`.

```sh
cp .env.example .env
uv run --locked python test_09_LLM_Node.py
```

## Run the Flaky Test Analyzer project

[test_Project_Flaky_Analyzer.py](test_Project_Flaky_Analyzer.py) is a LangGraph
agent that attaches to a Playwright framework. It runs the tests three times,
compares the builds and writes an HTML dashboard. It uses only the ideas from
examples 01 to 05. It makes no LLM calls and needs no API key.

You need [uv](https://docs.astral.sh/uv/), [Node.js](https://nodejs.org) and
internet access. From the Chapter 21 folder, run this one command.

```sh
uv run --locked python test_Project_Flaky_Analyzer.py
```

The first run also installs the framework's npm packages and Chromium. After
that, three builds take a little over a minute. The last lines print the link to the dashboard.

| Option | What it does |
| --- | --- |
| `--builds 5` | Runs the tests five times. The default is 3. |
| `--analyze-only` | Runs no tests. Reads the saved builds and rebuilds the dashboard. |
| `--headed` | Shows the browser. |
| `src/tests/login.spec.ts` | Runs only the spec files you name. |
| `--framework ../my-project` | Attaches to another Playwright project and runs all its tests. |

### How the agent works

```text
attach_framework -> run_build_1 -> run_build_2 -> run_build_3 -> read_builds -> triage -> build_dashboard
        |                                                            ^
        +----------------------- --analyze-only ---------------------+
```

The `triage` step calls a second, smaller graph once per test. That graph reuses
`route_by_status` from [example 04](test_04_Conditonal_Edges.py).

| Results across the builds | Verdict | Next step |
| --- | --- | --- |
| Passed every time | Stable pass | None |
| Failed every time | Real failure | File a bug |
| Mixed | Flaky | Quarantine it and fix the cause |

The next steps are suggestions on the dashboard. The agent does not file or
quarantine anything.

### Output files

Each full run replaces everything in `flaky_reports/`.

- `build_1.json`, `build_2.json`, `build_3.json` hold each build's results.
- `flaky_dashboard.html` shows the totals, the trend lines and every test.

### Read the dashboard

The top of the page shows the totals, a trend line for each kind of result and a summary of each build.

![The Flaky Test Dashboard with totals, three trend lines and a table of what happened in each build.](assets/screenshots/flaky_dashboard.webp)

The table lists every test with its result in each build, the verdict and a suggested next step. Flaky tests come first.

![The dashboard table: three flaky tests, three real failures and six stable passes, with each build's result.](assets/screenshots/flaky_dashboard_tests.webp)

Open **First error** under a test to see why it failed. Here the test added two products, but the cart badge showed 1 because TTA Cart ignored a click.

![A flaky test opened to show its error: the cart badge expected 2 and received 1.](assets/screenshots/flaky_dashboard_error.webp)

### The deliberately flaky tests

[ttacart-flaky.spec.ts](AdvancePlaywrightFramework3x/src/tests/flakyDemo/ttacart-flaky.spec.ts)
has three tests that each pass about half the time.

| Test | Why it is flaky |
| --- | --- |
| `error_user` adds two products | TTACart ignores about 30% of this user's clicks |
| Login on a slow network | The page takes 3 to 7 seconds, and the login waits only 5 |
| A user from the shared pool sorts products | Sorting is broken for one of the two users |

Expect different results on every run. A test that passes half the time still
gives the same result in all three builds about one time in four, so it can show
up as a stable pass or a real failure. Run more builds to catch it.

### About the framework folder

`AdvancePlaywrightFramework3x` is a copy of
[PramodDutta/AdvancePlaywrightFramework3x](https://github.com/PramodDutta/AdvancePlaywrightFramework3x)
at commit `f5cd18e`, plus the `flakyDemo` folder. If you install its packages
yourself, use `npm ci --ignore-scripts`. A plain `npm install` changes the Git
hooks setting of the repository around it.

## Upgrade LangGraph

To upgrade just LangGraph and update the chapter's lockfile, run this from the
chapter folder.

```sh
uv sync --upgrade-package langgraph
```

The direct equivalent of `pip install -U langgraph` is `uv pip install -U langgraph`.
That command changes only the environment. Use the command above to keep the
upgrade in `uv.lock`.

## How this project was created

These are the one-time commands used in the empty chapter folder. Skip them
when using the existing project.

```sh
uv init --bare --no-workspace --python 3.12
uv python pin 3.12
uv add -U langgraph
uv add playwright
uv run --locked playwright install chromium --no-shell
```

`uv add` installed LangGraph and Playwright, recorded both in `pyproject.toml`,
and generated `uv.lock`.
