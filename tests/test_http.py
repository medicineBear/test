import allure

from uv_demo.http_demo import fetch_local_ok


@allure.feature("requests")
def test_requests_reads_local_server() -> None:
    assert fetch_local_ok() == "ok"