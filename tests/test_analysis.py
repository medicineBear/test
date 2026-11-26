import allure
import pytest

from uv_demo.analysis import summarize


@allure.feature("pandas", "numpy")
def test_pandas_numpy_summarize() -> None:
    stats = summarize([1, 2, 3, 4])
    assert stats["sum"] == 10
    assert stats["mean"] == 2.5


@allure.feature("pandas")
def test_summarize_rejects_empty() -> None:
    with pytest.raises(ValueError):
        summarize([])