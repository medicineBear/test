from pathlib import Path

import allure

from uv_demo.browser import read_local_title

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


@allure.feature("playwright")
def test_playwright_reads_local_title() -> None:
    title = read_local_title(FIXTURES / "page.html")
    assert title == "uv-demo"