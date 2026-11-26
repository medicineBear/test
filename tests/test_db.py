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


@allure.feature("sqlalchemy", "pymysql")
def test_sqlalchemy_mysql_roundtrip() -> None:
    with temporary_database(
        image="mysql:8.4",
        environment={
            "MYSQL_ROOT_PASSWORD": "uvdemo",
            "MYSQL_DATABASE": "uvdemo",
            "MYSQL_ROOT_HOST": "%",
        },
        container_port=3306,
        url_template="mysql+pymysql://root:uvdemo@127.0.0.1:{port}/uvdemo",
    ) as url:
        assert roundtrip_note(url) == "uv-demo"