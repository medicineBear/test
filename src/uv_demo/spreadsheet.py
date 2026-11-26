import tempfile
from pathlib import Path

from openpyxl import Workbook, load_workbook


def roundtrip_cell(value: str) -> str:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "cell.xlsx"
        workbook = Workbook()
        workbook.active["A1"] = value
        workbook.save(path)
        workbook.close()
        loaded = load_workbook(path)
        try:
            return str(loaded.active["A1"].value)
        finally:
            loaded.close()