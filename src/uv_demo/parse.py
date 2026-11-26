from pathlib import Path

import orjson
import yaml
from lxml import etree


def load_order(path: Path) -> dict[str, str | int]:
    root = etree.parse(path).getroot()
    item = root.find("item")
    return {
        "id": root.get("id"),
        "sku": item.get("sku"),
        "qty": int(item.get("qty")),
    }


def load_json(path: Path) -> dict[str, str | int]:
    return orjson.loads(path.read_bytes())


def load_yaml(path: Path) -> dict[str, str | int]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))