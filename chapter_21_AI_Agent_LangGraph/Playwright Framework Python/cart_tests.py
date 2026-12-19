"""Live TTACart checks using the demo accounts listed on the login page."""

import os

from playwright.sync_api import Page, expect

URL = os.getenv("TTA_CART_URL", "https://app.thetestingacademy.com/playwright/ttacart/")


def login(page: Page, username: str, timeout_ms: int) -> None:
    page.goto(URL, wait_until="domcontentloaded")
    page.get_by_test_id("username").fill(username)
    page.get_by_test_id("password").fill("tta_secret")
    page.get_by_test_id("login-button").click()
    expect(
        page.get_by_test_id("title"),
        f"{username} did not reach Products within {timeout_ms} ms",
    ).to_have_text("Products", timeout=timeout_ms)


def add_backpack_to_cart(page: Page, timeout_ms: int) -> None:
    login(page, "standard_user", timeout_ms)
    page.get_by_test_id("add-to-cart-tta-practice-backpack").click()
    page.get_by_test_id("shopping-cart-link").click()
    expect(page.get_by_test_id("title")).to_have_text("Your Cart")
    expect(page.get_by_test_id("inventory-item-name")).to_have_text(
        "TTA Practice Backpack"
    )


def sort_prices_low_to_high(page: Page, timeout_ms: int) -> None:
    login(page, "problem_user", timeout_ms)
    page.get_by_role("combobox", name="Sort products").select_option(
        label="Price (low to high)"
    )
    prices = page.get_by_test_id("inventory-item-price")
    expect(prices.nth(1)).to_be_visible()
    actual = prices.all_text_contents()
    expected = sorted(actual, key=lambda price: float(price.removeprefix("$")))
    expect(prices, f"Expected low to high, got {', '.join(actual)}").to_have_text(
        expected, timeout=1_000
    )


def slow_login(page: Page, timeout_ms: int) -> None:
    login(page, "performance_glitch_user", timeout_ms)
