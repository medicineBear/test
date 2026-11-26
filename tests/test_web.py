import allure

from uv_demo.web_demo import fetch_local_api


@allure.feature("fastapi", "uvicorn")
def test_fastapi_uvicorn_returns_message() -> None:
    assert fetch_local_api() == {"message": "uv-demo"}