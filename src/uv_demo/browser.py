from pathlib import Path

from playwright.sync_api import sync_playwright


def read_local_title(path: Path) -> str:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.set_default_timeout(10_000)
            page.goto(path.resolve().as_uri())
            return page.locator("#title").inner_text()
        finally:
            browser.close()