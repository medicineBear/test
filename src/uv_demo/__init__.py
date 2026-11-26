from pathlib import Path

from uv_demo.analysis import summarize
from uv_demo.db import roundtrip_sqlite
from uv_demo.http_demo import fetch_local_ok
from uv_demo.parse import load_json, load_order, load_yaml
from uv_demo.spreadsheet import roundtrip_cell
from uv_demo.web_demo import fetch_local_api


def main() -> None:
    fixtures = Path(__file__).resolve().parents[2] / "fixtures"
    order = load_order(fixtures / "sample.xml")
    document = load_json(fixtures / "sample.json")
    config = load_yaml(fixtures / "sample.yaml")
    stats = summarize([1, 2, 3, 4])
    body = fetch_local_ok()
    cell = roundtrip_cell("uv-demo")
    note = roundtrip_sqlite()
    api = fetch_local_api()
    print(f"order={order}")
    print(f"json={document}")
    print(f"yaml={config}")
    print(f"summary={stats}")
    print(f"http={body}")
    print(f"cell={cell}")
    print(f"sqlite={note}")
    print(f"api={api}")