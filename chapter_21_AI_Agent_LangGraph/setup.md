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
