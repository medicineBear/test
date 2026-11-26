import subprocess
import time
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine, text


@contextmanager
def temporary_database(
    image: str,
    environment: dict[str, str],
    container_port: int,
    url_template: str,
    timeout: float = 60,
) -> Iterator[str]:
    command = ["docker", "run", "-d", "--rm", "-p", f"127.0.0.1::{container_port}"]
    for key, value in environment.items():
        command.extend(["-e", f"{key}={value}"])
    command.append(image)
    container_id = ""
    try:
        started = subprocess.run(command, check=True, capture_output=True, text=True)
        container_id = started.stdout.strip()
        mapped = subprocess.run(
            ["docker", "port", container_id, f"{container_port}/tcp"],
            check=True,
            capture_output=True,
            text=True,
        )
        host_port = _localhost_port(mapped.stdout)
        url = url_template.format(port=host_port)
        _wait_until_ready(url, timeout)
        yield url
    finally:
        if container_id:
            subprocess.run(["docker", "rm", "-f", container_id], check=False)


def _localhost_port(port_output: str) -> int:
    for line in port_output.splitlines():
        cleaned = line.strip()
        if cleaned.startswith("127.0.0.1:"):
            return int(cleaned.rsplit(":", 1)[1])
    raise RuntimeError(f"docker port did not publish 127.0.0.1: {port_output!r}")


def _wait_until_ready(url: str, timeout: float) -> None:
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        engine = create_engine(url, connect_args={"connect_timeout": 2})
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except Exception as exc:
            last_error = exc
            time.sleep(0.5)
        finally:
            engine.dispose()
    raise TimeoutError("database was not ready") from last_error