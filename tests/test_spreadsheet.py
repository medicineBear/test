import allure

from uv_demo.spreadsheet import roundtrip_cell


@allure.feature("openpyxl")
def test_openpyxl_roundtrip() -> None:
    assert roundtrip_cell("uv-demo") == "uv-demo"