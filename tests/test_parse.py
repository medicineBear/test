from pathlib import Path

import allure

from uv_demo.parse import load_json, load_order, load_yaml

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


@allure.feature("lxml")
def test_lxml_reads_order() -> None:
    order = load_order(FIXTURES / "sample.xml")
    assert order == {"id": "1001", "sku": "A1", "qty": 2}


@allure.feature("orjson")
def test_orjson_reads_document() -> None:
    document = load_json(FIXTURES / "sample.json")
    assert document == {"name": "uv-demo", "count": 3}


@allure.feature("pyyaml")
def test_yaml_reads_document() -> None:
    document = load_yaml(FIXTURES / "sample.yaml")
    assert document == {"name": "uv-demo", "count": 3}