import allure


@allure.feature("pytest-xdist")
def test_xdist_reports_worker_id(worker_id: str) -> None:
    assert worker_id == "master" or worker_id.startswith("gw")
