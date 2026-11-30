from pathlib import Path

import allure
from playwright.sync_api import Page, expect

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


@allure.feature("pytest-playwright")
def test_pytest_playwright_reads_local_title(page: Page) -> None:
    page.goto((FIXTURES / "page.html").resolve().as_uri())
    expect(page.locator("#title")).to_have_text("uv-demo")
