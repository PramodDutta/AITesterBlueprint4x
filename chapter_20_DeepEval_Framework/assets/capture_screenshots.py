"""Capture the README screenshots of the chatbot, the RAG Explorer and the
DeepEval dashboard.

Needs all four services running (5173/8201, 8202, 8203) and real results on
the dashboard. Then, from chapter_20_DeepEval_Framework/:

    uv run --no-project --with playwright --with pillow python assets/capture_screenshots.py

Writes WebP files to assets/screenshots/. The RAG Explorer's Ingest page is
deliberately not captured: it lists data/uploads/, where personal documents
can end up.
"""
from __future__ import annotations

import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import Page, sync_playwright

OUT = Path(__file__).resolve().parent / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
VIEW = {"width": 1440, "height": 900}


def save(page: Page, name: str, full_page: bool = False, clip: dict | None = None) -> None:
    png = page.screenshot(full_page=full_page, clip=clip)
    img = Image.open(io.BytesIO(png)).convert("RGB")
    img.save(OUT / f"{name}.webp", "WEBP", quality=82, method=6)
    print(f"saved {name}.webp {img.size}")


def chatbot(page: Page) -> None:
    page.goto("http://localhost:5173")
    page.wait_for_load_state("networkidle")
    for q in ("How long does express shipping take?", "Can I return a hoodie after 35 days?"):
        before = page.locator(".bubble.assistant .content:not(.typing)").count()
        page.fill(".composer input", q)
        page.keyboard.press("Enter")
        # done when a new, non-typing assistant bubble has appeared
        page.wait_for_function(
            "n => document.querySelectorAll('.bubble.assistant .content:not(.typing)').length > n "
            "&& !document.querySelector('.typing')", arg=before, timeout=90_000)
        page.wait_for_timeout(800)
    save(page, "01_chatbot_ui")


def rag(page: Page) -> None:
    page.goto("http://localhost:8202/")
    page.wait_for_load_state("networkidle")
    save(page, "02_rag_dashboard")

    page.goto("http://localhost:8202/search?q=What+does+overnight+shipping+cost%3F&k=4")
    page.wait_for_load_state("networkidle")
    save(page, "03_rag_search")

    page.goto("http://localhost:8202/chat")
    page.fill("#msg", "Can I return earbuds I already opened?")
    page.click("#composer button[type=submit]")
    page.wait_for_function("() => document.querySelector('#retrieval').innerText.trim().length > 40",
                           timeout=90_000)
    page.wait_for_timeout(1500)
    save(page, "04_rag_chat")


def dashboard(page: Page) -> None:
    page.goto("http://localhost:8203/")
    page.wait_for_selector(".card")
    page.wait_for_timeout(1500)
    save(page, "05_dashboard_grid")

    # the Details drill-down of the first card that has a result
    card = page.locator(".card:has(.badge.pass), .card:has(.badge.fail)").first
    card.locator("button:has-text('Details')").click()
    page.wait_for_selector("#mask.on")
    page.wait_for_timeout(800)
    save(page, "06_dashboard_details")
    page.keyboard.press("Escape")
    page.evaluate("document.querySelector('#mask').classList.remove('on')")

    page.click("#btn-datasets")
    page.wait_for_selector("#ds-mask.on")
    page.wait_for_timeout(1200)
    save(page, "07_dashboard_datasets")
    page.evaluate("document.querySelector('#ds-mask').classList.remove('on')")

    page.select_option("#target", "rag")
    page.select_option("#source", "csv:3")
    page.wait_for_timeout(1500)
    save(page, "08_dashboard_rag_csv")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=VIEW, device_scale_factor=1)
        chatbot(page)
        rag(page)
        dashboard(page)
        browser.close()
