# Hello World with DeepEval and uv

This chapter uses Python 3.12 and DeepEval 4.3.7. The first test checks the output of a local greeting function and runs without an API key.

## Set up the chapter

Check that `uv` is available with `uv --version`. If you need to install it, follow the [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/).

From the repository root, open the chapter folder and run `uv sync --locked`. On a fresh copy, this creates `.venv` and installs DeepEval and its dependencies at the versions recorded in `uv.lock`.

```sh
cd chapter_19_DeepEval_Basics
uv sync --locked
```

## Run the starter test

Run this from the chapter folder whenever you edit a test. `uv run` selects the chapter's virtual environment automatically.

```sh
uv run deepeval test run test_hello_world.py
```

Look for `1 passed` and an Exact Match score of `1.0`.

## Write your next test

Open [test_hello_world.py](test_hello_world.py). The `input` is the name passed to `greet()`, `actual_output` is what the function returned, and `expected_output` is the greeting you wanted. DeepEval's Exact Match metric checks every character, including punctuation. [Exact Match documentation](https://deepeval.com/docs/metrics-exact-match)

Copy `test_hello_world()` into the same file, rename the copy to `test_hello_ada()`, set `name = "Ada"`, and change `expected_output` to `"Hello, Ada!"`. Run the same command again to see both tests pass.

## Start a new DeepEval project from scratch

If you want to recreate this setup yourself, run these commands in a new, empty folder.

```sh
uv init --bare --no-workspace --python 3.12
uv python pin 3.12
uv venv --python 3.12
uv add "deepeval==4.3.7"
```

`uv venv` creates the project's `.venv`. `uv add` installs DeepEval there, records it in `pyproject.toml`, and generates `uv.lock`. Copy `test_hello_world.py` into that folder and run `uv run deepeval test run test_hello_world.py`.
