import allure
import pytest

_attempts = {"count": 0}


@allure.feature("pytest-rerunfailures")
@pytest.mark.flaky(reruns=1)
def test_rerunfailures_passes_on_second_attempt() -> None:
    _attempts["count"] += 1
    assert _attempts["count"] >= 2
