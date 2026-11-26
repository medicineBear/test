import subprocess
import sys

import allure

from uv_demo.packaging_entry import main


@allure.feature("pyinstaller")
def test_packaging_entry_prints_banner(capsys: object) -> None:
    main()
    captured = capsys.readouterr()
    assert "uv-demo package entry" in captured.out


@allure.feature("pyinstaller")
def test_pyinstaller_version() -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--version"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0