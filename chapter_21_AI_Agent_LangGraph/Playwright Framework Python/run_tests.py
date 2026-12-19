"""Run each check in a fresh browser context, retry once, and write result.json."""

import json
import sys
from pathlib import Path

from playwright.sync_api import Browser, Error, sync_playwright

from cart_tests import add_backpack_to_cart, slow_login, sort_prices_low_to_high

REPORT = Path(__file__).parent / "output" / "playwright" / "result.json"
TESTS = (add_backpack_to_cart, sort_prices_low_to_high, slow_login)


def run_case(browser: Browser, test) -> dict:
    attempts = []
    # Give a slow login more time on the second attempt.
    for timeout_ms in (1_500, 12_000):
        with browser.new_context() as context:
            try:
                test(context.new_page(), timeout_ms)
            except (AssertionError, Error) as exc:
                attempts.append({"status": "failed", "error": str(exc).split("\n")[0]})
                continue
            attempts.append({"status": "passed"})
            break

    status = attempts[-1]["status"]
    if status == "passed" and len(attempts) > 1:
        status = "flaky"
    return {"test_name": test.__name__, "status": status, "attempts": attempts}


def run_tests() -> list[dict]:
    results = []
    with sync_playwright() as playwright:
        playwright.selectors.set_test_id_attribute("data-test")
        with playwright.chromium.launch(
            channel="chromium", headless="--headed" not in sys.argv
        ) as browser:
            for test in TESTS:
                result = run_case(browser, test)
                results.append(result)
                history = " -> ".join(a["status"] for a in result["attempts"])
                print(f"{test.__name__:<24} {history} ({result['status']})", flush=True)

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Report saved to {REPORT}")
    return results


if __name__ == "__main__":
    results = run_tests()
    raise SystemExit(1 if any(row["status"] == "failed" for row in results) else 0)
