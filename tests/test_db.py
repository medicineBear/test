import allure

from tests.docker_db import temporary_database
from uv_demo.db import roundtrip_note, roundtrip_sqlite


@allure.feature("sqlalchemy")
def test_sqlalchemy_sqlite_roundtrip() -> None:
    assert roundtrip_sqlite() == "uv-demo"


@allure.feature("sqlalchemy", "psycopg")
def test_sqlalchemy_postgres_roundtrip() -> None:
    with temporary_database(
        image="postgres:16-alpine",
        environment={
            "POSTGRES_USER": "uvdemo",
            "POSTGRES_PASSWORD": "uvdemo",
            "POSTGRES_DB": "uvdemo",
        },
        container_port=5432,
        url_template="postgresql+psycopg://uvdemo:uvdemo@127.0.0.1:{port}/uvdemo",
    ) as url:
        assert roundtrip_note(url) == "uv-demo"