import allure

from uv_demo.db import roundtrip_sqlite


@allure.feature("sqlalchemy")
def test_sqlalchemy_sqlite_roundtrip() -> None:
    assert roundtrip_sqlite() == "uv-demo"