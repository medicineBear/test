# 数据库与 FastAPI 最小用例 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 给 `uv-demo` 加上 SQLAlchemy 对 SQLite、PostgreSQL、MySQL 的一次读写，以及一个不连数据库的 FastAPI 接口，并在这台 Mac 上跑通。

**Architecture:** `db.py` 只负责用 SQLAlchemy 建表、写入 `uv-demo`、再读回。SQLite 使用临时文件。PostgreSQL 和 MySQL 由 `tests/docker_db.py` 用 Docker 命令拉起，测试把 URL 传给同一个函数。`web_demo.py` 在本机临时端口启动 uvicorn，用已有的 `requests` 请求 `GET /`。`main()` 只调用 SQLite 和 FastAPI。

**Tech Stack:** Python 3.13、uv、SQLAlchemy、psycopg、PyMySQL、cryptography、FastAPI、uvicorn、Docker 命令、已有的 pytest 与 requests。

**Spec:** `docs/superpowers/specs/2026-11-26-database-and-fastapi-design.md`

---

## 文件职责

| 文件                      | 职责                                     |
| ------------------------- | ---------------------------------------- |
| `pyproject.toml`          | 增加六个直接依赖，不写版本上限           |
| `uv.lock`                 | Mac 对公网 PyPI 的锁定结果，提交         |
| `src/uv_demo/db.py`       | `roundtrip_note` 与 `roundtrip_sqlite`   |
| `src/uv_demo/web_demo.py` | FastAPI 应用与 `fetch_local_api`         |
| `tests/docker_db.py`      | 临时 PostgreSQL / MySQL 容器，仅测试导入 |
| `tests/test_db.py`        | 三个数据库的成功路径                     |
| `tests/test_web.py`       | FastAPI 的成功路径                       |
| `src/uv_demo/__init__.py` | `main()` 追加 SQLite 和 FastAPI          |
| `README.md`               | 补上 Docker 条件和镜像不进 Nexus 的说明  |

不要新增上表之外的测试文件。不要把容器启动放进 `src/`。不要安装 `uvicorn[standard]`、`httpx`、Flask、Django 或 `testcontainers`。不要拆可选依赖组。不要把 Nexus 地址写进仓库。不要使用 `uv sync --frozen` 或 `uv sync --locked`。Docker 不可用时不要跳过测试。

已有的解析、计算、HTTP、表格、浏览器和打包用例保持原样。实现时遵循 @test-driven-development。除任务 1 的安装外，先写失败测试，再写实现。

## Task 1: 加入依赖

**Files:**

- Modify: `pyproject.toml`
- Modify: `uv.lock`

- [ ] **Step 1: 用 uv 加入六个包**

在仓库根目录执行。不要加 `--dev`。不要写版本上限。`uv add` 自己写入的下限可以保留。`psycopg` 必须带 `binary` extra。`uvicorn` 不要带 `standard` extra。

```bash
uv add sqlalchemy "psycopg[binary]" pymysql cryptography fastapi uvicorn
```

Expected: 退出码 0。`pyproject.toml` 的 `[project].dependencies` 同时含有 `sqlalchemy`、`psycopg`、`pymysql`、`cryptography`、`fastapi`、`uvicorn`。其中 psycopg 那一项带 `[binary]`。生成或更新 `uv.lock`。

- [ ] **Step 2: 确认锁文件和导入**

```bash
rg '^name = "(sqlalchemy|psycopg|psycopg-binary|pymysql|cryptography|fastapi|uvicorn)"$' uv.lock
uv run python -c "import cryptography, fastapi, psycopg, pymysql, sqlalchemy, uvicorn"
```

Expected: `rg` 打印这七个 `name` 行，包括 `psycopg-binary`。Python 命令退出码 0。

- [ ] **Step 3: Commit**

```bash
git add pyproject.toml uv.lock
git commit -m "$(cat <<'EOF'
把数据库和 FastAPI 的依赖加入项目。

Windows 上重新锁定时，这些包才会进 Nexus 缓存。

EOF
)"
```

## Task 2: SQLite 读写

**Files:**

- Create: `tests/test_db.py`
- Create: `src/uv_demo/db.py`
- Test: `tests/test_db.py`

- [ ] **Step 1: 写失败测试**

创建 `tests/test_db.py`，这一步只放 SQLite 用例：

```python
import allure

from uv_demo.db import roundtrip_sqlite


@allure.feature("sqlalchemy")
def test_sqlalchemy_sqlite_roundtrip() -> None:
    assert roundtrip_sqlite() == "uv-demo"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_db.py::test_sqlalchemy_sqlite_roundtrip -v
```

Expected: FAIL，原因是 `uv_demo.db` 不存在或 `roundtrip_sqlite` 未定义。

- [ ] **Step 3: 写最小实现**

创建 `src/uv_demo/db.py`：

```python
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
```

三个数据库以后都调用 `roundtrip_note`。不要在这个文件里启动 Docker。异常不要包装。

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_db.py::test_sqlalchemy_sqlite_roundtrip -v
```

Expected: PASS。

- [ ] **Step 5: Commit**

```bash
git add tests/test_db.py src/uv_demo/db.py
git commit -m "$(cat <<'EOF'
用 SQLAlchemy 在临时 SQLite 文件里写入并读回一行。

命令行和测试都能跑，不需要 Docker。

EOF
)"
```

## Task 3: FastAPI 接口

**Files:**

- Create: `tests/test_web.py`
- Create: `src/uv_demo/web_demo.py`
- Test: `tests/test_web.py`

- [ ] **Step 1: 写失败测试**

创建 `tests/test_web.py`：

```python
import allure

from uv_demo.web_demo import fetch_local_api


@allure.feature("fastapi", "uvicorn")
def test_fastapi_uvicorn_returns_message() -> None:
    assert fetch_local_api() == {"message": "uv-demo"}
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_web.py::test_fastapi_uvicorn_returns_message -v
```

Expected: FAIL，原因是 `uv_demo.web_demo` 不存在或 `fetch_local_api` 未定义。

- [ ] **Step 3: 写最小实现**

创建 `src/uv_demo/web_demo.py`。`Config.bind_socket()` 返回一个 `socket.socket`，用 `getsockname()[1]` 读取实际端口。

```python
import time
from threading import Thread

import requests
import uvicorn
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def index() -> dict[str, str]:
    return {"message": "uv-demo"}


def fetch_local_api() -> dict[str, str]:
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=0,
        log_level="warning",
        access_log=False,
    )
    sock = config.bind_socket()
    port = sock.getsockname()[1]
    server = uvicorn.Server(config)
    thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 5
        while not server.started:
            if time.monotonic() >= deadline:
                raise TimeoutError("uvicorn did not start")
            time.sleep(0.05)
        response = requests.get(f"http://127.0.0.1:{port}/", timeout=5)
        response.raise_for_status()
        return response.json()
    finally:
        server.should_exit = True
        thread.join(timeout=5)
```

不要连接数据库，也不要改用 FastAPI 的 `TestClient`。`TestClient` 不会启动 uvicorn。

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_web.py::test_fastapi_uvicorn_returns_message -v
```

Expected: PASS。

- [ ] **Step 5: Commit**

```bash
git add tests/test_web.py src/uv_demo/web_demo.py
git commit -m "$(cat <<'EOF'
用本机 uvicorn 启动 FastAPI，并读回固定 JSON。

这个接口不连接数据库。

EOF
)"
```

## Task 4: 临时 PostgreSQL

**Files:**

- Create: `tests/docker_db.py`
- Modify: `tests/test_db.py`
- Test: `tests/test_db.py`

这一步开始需要本机 Docker 已经启动。第一次 `docker run` 会从 Docker Hub 拉取 `postgres:16-alpine`，拉取时间不计入就绪超时。

- [ ] **Step 1: 写失败测试**

把 `tests/test_db.py` 整文件替换为下面的内容。这一步加入 PostgreSQL 用例和 `temporary_database` 的导入，SQLite 用例保持不变。

```python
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
```

pytest 把仓库根放进 `sys.path`，所以 `from tests.docker_db import temporary_database` 可以工作。不要预先修改 pytest 的 `pythonpath`。只有这个导入确实失败时，才在 `[tool.pytest.ini_options]` 增加 `pythonpath = ["."]`。

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_db.py::test_sqlalchemy_postgres_roundtrip -v
```

Expected: FAIL，原因是 `tests.docker_db` 不存在。SQLite 用例不要在这一步重写。

- [ ] **Step 3: 写临时容器**

创建 `tests/docker_db.py`：

```python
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
```

就绪检查只执行 `SELECT 1`，不建表。`connect_timeout` 只放在这次检查上，避免一次挂起的连接吃掉规格里的 60 秒。`docker rm` 失败时不要再抛异常。不要指定固定容器名，也不要经过 shell。

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_db.py::test_sqlalchemy_postgres_roundtrip -v
```

Expected: PASS。镜像尚未在本机时，命令会先花时间拉取，然后在 60 秒内连上数据库。没有 `docker` 或 Docker 未启动时，失败是预期结果，不要改成跳过。

- [ ] **Step 5: Commit**

```bash
git add tests/docker_db.py tests/test_db.py
git commit -m "$(cat <<'EOF'
在测试里用 Docker 拉起临时 PostgreSQL 并完成一次读写。

库代码不调用 Docker，容器在用例结束时删除。

EOF
)"
```

## Task 5: 临时 MySQL

**Files:**

- Modify: `tests/test_db.py`
- Test: `tests/test_db.py`

第一次运行会从 Docker Hub 拉取 `mysql:8.4`。

- [ ] **Step 1: 追加 MySQL 用例**

在 `tests/test_db.py` 末尾追加：

```python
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
```

`MYSQL_ROOT_HOST=%` 必须保留。官方镜像默认只允许 root 从容器内部登录，宿主机连不上。

- [ ] **Step 2: 运行测试**

```bash
uv run pytest tests/test_db.py::test_sqlalchemy_mysql_roundtrip -v
```

Expected: PASS。`temporary_database` 已经是通用的，这一步不需要新的容器实现。若失败，只修正 MySQL 的环境变量或就绪检查，不要复制第二套启动代码。不要跳过。

- [ ] **Step 3: Commit**

```bash
git add tests/test_db.py
git commit -m "$(cat <<'EOF'
用同一套临时容器对 MySQL 做一次读写。

root 允许从宿主机连接，PyMySQL 才能在容器端口上登录。

EOF
)"
```

## Task 6: 命令行、README 和总验收

**Files:**

- Modify: `src/uv_demo/__init__.py`
- Modify: `README.md`

- [ ] **Step 1: 扩展 `main()`**

把 `src/uv_demo/__init__.py` 整文件替换为：

```python
from pathlib import Path

from uv_demo.analysis import summarize
from uv_demo.db import roundtrip_sqlite
from uv_demo.http_demo import fetch_local_ok
from uv_demo.parse import load_json, load_order, load_yaml
from uv_demo.spreadsheet import roundtrip_cell
from uv_demo.web_demo import fetch_local_api


def main() -> None:
    fixtures = Path(__file__).resolve().parents[2] / "fixtures"
    order = load_order(fixtures / "sample.xml")
    document = load_json(fixtures / "sample.json")
    config = load_yaml(fixtures / "sample.yaml")
    stats = summarize([1, 2, 3, 4])
    body = fetch_local_ok()
    cell = roundtrip_cell("uv-demo")
    note = roundtrip_sqlite()
    api = fetch_local_api()
    print(f"order={order}")
    print(f"json={document}")
    print(f"yaml={config}")
    print(f"summary={stats}")
    print(f"http={body}")
    print(f"cell={cell}")
    print(f"sqlite={note}")
    print(f"api={api}")
```

不要在 `main()` 里调用 PostgreSQL、MySQL、Playwright 或 PyInstaller。任何一步抛出的异常都不要捕获。

- [ ] **Step 2: 补 README**

把 `README.md` 整文件替换为：

````markdown
# uv-demo

这个仓库用最小用例安装并演示一组基础包，便于之后在能访问 Nexus 的 Windows 机器上把这些包缓存进 Nexus 的 PyPI 代理。

## 在 Mac 上运行

```bash
uv sync
uv run playwright install chromium
uv run pytest
uv run uv-demo
```

`uv sync` 使用公网 PyPI。`pytest` 把 Allure 原始结果写到 `allure-results/`。

跑 `pytest` 之前，本机 Docker 要已经启动。PostgreSQL 和 MySQL 用例会拉取 `postgres:16-alpine` 和 `mysql:8.4`，镜像来自 Docker Hub，不经过 Nexus。第一次拉取可能比较慢。`uv run uv-demo` 不启动 Docker，输出里会多出 SQLite 读回的值和 FastAPI 返回的 `message`。

## 可选的 HTML 报告

本机安装了 Allure 命令行时：

```bash
allure generate allure-results -o allure-report
```

没有该命令行不影响测试。

## 在 Windows 上通过 Nexus 拉取

把地址换成 Nexus 的 PyPI simple 索引，然后重新锁定并安装。这次安装会让 Nexus 代理缓存这些包。

```powershell
$env:UV_DEFAULT_INDEX = "<Nexus 的 PyPI simple 地址>"
uv lock
uv sync
```

不要使用 `uv sync --frozen` 或 `uv sync --locked`。这两种方式会沿用锁文件里的公网地址，下载不经过 Nexus。Windows 上改写后的 `uv.lock` 不必提交。仓库里保留的是 Mac 对公网 PyPI 的锁定结果。

这次新增的 Python 包会在重新锁定后经过 Nexus。Docker 镜像不会。

## 在 Windows 上打包 exe

测试不会执行这一步。在 Windows 上可以运行：

```powershell
uv run pyinstaller --onefile --name uv-demo-entry src/uv_demo/packaging_entry.py
```

产物为 `dist/uv-demo-entry.exe`。
````

保持原来的五块标题。只增加 Mac 运行条件，以及 Windows 小节最后那一句。

- [ ] **Step 3: 跑完全部验收**

Docker 要处于启动状态。

```bash
uv sync
uv run playwright install chromium
uv run pytest
find allure-results -name '*-result.json' -print
uv run uv-demo
```

Expected:

- `uv sync` 退出码 0。
- `uv run pytest` 退出码 0，14 passed。原有 10 个用例加上 SQLite、PostgreSQL、MySQL、FastAPI 各 1 个。
- `find` 至少打印一个 `*-result.json` 路径。
- `uv run uv-demo` 退出码 0。输出同时包含原有的 `1001`、`A1`、`2.5`、`http=ok`，以及 `sqlite=uv-demo` 和 `api=` 那一行里的 `uv-demo`。

不要生成 Allure HTML，不要构建 exe，不要验证 Nexus。

- [ ] **Step 4: Commit**

确认 `git status` 没有 `allure-results/`、`allure-report/`、`dist/` 或 `*.spec`。

```bash
git add src/uv_demo/__init__.py README.md
git commit -m "$(cat <<'EOF'
把 SQLite 和 FastAPI 接进命令行，并写上 Docker 运行条件。

PostgreSQL 和 MySQL 仍只在 pytest 里运行。

EOF
)"
```
