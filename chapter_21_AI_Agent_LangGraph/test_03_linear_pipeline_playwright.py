"""Run a live VWO sign-in validation test in headed Chromium."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from playwright.sync_api import Browser, Error, Playwright, expect, sync_playwright

LOGIN_URL = "https://app.vwo.com/"
LOGIN_ERROR = "Your email, password, IP address or location did not match"


class State(TypedDict, total=False):
    test_name: str
    browser: str
    status: str
    error: str
    cleaned_up: bool


def run_pipeline(playwright: Playwright) -> State:
    # Keep the live browser out of the graph's printable state.
    browser: Browser | None = None

    def setup(state: State) -> dict:
        nonlocal browser
        browser = playwright.chromium.launch(headless=False, slow_mo=800)
        return {"browser": browser.browser_type.name}

    def execute(state: State) -> dict:
        assert browser is not None, "setup must launch Chromium before execute"
        try:
            page = browser.new_page()
            page.goto(LOGIN_URL, wait_until="domcontentloaded")

            # Submit the empty form without using any account credentials.
            email = page.get_by_role("textbox", name="Email address", exact=True)
            password = page.get_by_placeholder("Enter password", exact=True).filter(visible=True)
            expect(email).to_have_value("")
            expect(password).to_have_value("")
            message = page.get_by_text(LOGIN_ERROR, exact=True)
            expect(message).to_be_hidden()
            page.get_by_role("button", name="Sign in", exact=True).click()
            expect(message).to_be_visible(timeout=10_000)
            return {"status": "passed"}
        except (AssertionError, Error) as exc:
            # Let the graph run teardown even when the check fails.
            return {"status": "failed", "error": str(exc)}

    def teardown(state: State) -> dict:
        assert browser is not None, "setup must launch Chromium before teardown"
        browser.close()
        return {"cleaned_up": not browser.is_connected()}

    builder = StateGraph(State)
    builder.add_node("setup", setup)
    builder.add_node("execute", execute)
    builder.add_node("teardown", teardown)

    builder.add_edge(START, "setup")
    builder.add_edge("setup", "execute")
    builder.add_edge("execute", "teardown")
    builder.add_edge("teardown", END)
    app = builder.compile()

    # Collect updates from one run so we only open the browser once.
    result: State = {"test_name": "vwo_rejects_empty_login"}
    for step in app.stream(result, stream_mode="updates"):
        for node, update in step.items():
            result.update(update)
            print(f"{node:<9} changed -> {update}", flush=True)
    return result


if __name__ == "__main__":
    with sync_playwright() as playwright:
        result = run_pipeline(playwright)

    print("\nFinal state:", result)
    if result["status"] != "passed" or not result["cleaned_up"]:
        raise SystemExit(1)
