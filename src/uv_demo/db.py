import tempfile
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


def roundtrip_note(url: str) -> str:
    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            connection.execute(text("CREATE TABLE notes (body VARCHAR(32) NOT NULL)"))
            connection.execute(
                text("INSERT INTO notes (body) VALUES (:body)"),
                {"body": "uv-demo"},
            )
            found = connection.execute(text("SELECT body FROM notes")).scalar_one()
        return str(found)
    finally:
        engine.dispose()


def roundtrip_sqlite() -> str:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "demo.db"
        url = str(URL.create("sqlite", database=str(path)))
        return roundtrip_note(url)