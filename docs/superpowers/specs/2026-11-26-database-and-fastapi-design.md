# 数据库与 FastAPI 最小用例

## 目的

在现有的 Nexus 基础包用例上，再增加一组最小、可运行的演示，让这台 Mac 用公网 PyPI 安装并跑通它们。之后在能访问 Nexus 的 Windows 机器上重新锁定时，这些包及其传递依赖也会被 PyPI 代理缓存。

演示分两条，运行时互不调用：

- 用 SQLAlchemy 对 SQLite、PostgreSQL、MySQL 做同一次读写：建表、写入 `uv-demo`、再读回。
- 用 FastAPI 和 uvicorn 在本机起一个接口，`GET /` 返回固定 JSON。不连接数据库。

## 与当前仓库的关系

沿用 `docs/superpowers/specs/2026-11-26-nexus-baseline-packages-design.md` 里的仓库约定：依赖全部放在 `[project.dependencies]`，不拆可选依赖组；仓库不写入 Nexus 地址；Mac 提交公网 PyPI 的 `uv.lock`；Windows 要让下载经过 Nexus，必须在设置 `UV_DEFAULT_INDEX` 之后重新锁定。

本规格只增加下面写明的模块、测试、依赖和 README 段落。已有的解析、计算、HTTP、表格、浏览器和打包用例保持不变。

## 已确认的约束

- SQLite 进入 `uv run pytest` 和 `uv run uv-demo`。
- PostgreSQL 和 MySQL 只进入 `uv run pytest`。测试自己用 Docker 命令拉起临时库，结束时关掉。不要求机器上预先有数据库。
- 三个数据库都通过 SQLAlchemy 执行同一条 SQL。驱动是 `psycopg` 和 `PyMySQL`。不使用 `testcontainers`，也不把容器启动写进 `src/`。
- FastAPI 是独立接口。`pytest` 和 `uv run uv-demo` 都运行它。不连接任何数据库。
- 库函数返回普通的 `dict` 或 `str`。库自己的异常直接向外抛，不包装成自定义异常类型。
- 不写版本上限。实现时用 `uv add` 加入依赖，由它写入下限并更新 `uv.lock`。
- Docker 镜像从 Docker Hub 拉取，不经过 Nexus，也不算作本次要缓存的 Python 包。镜像标签写死，不用 `latest`。
- 没有 `docker` 命令、Docker 未启动、或镜像拉取失败时，PostgreSQL 和 MySQL 用例失败，不跳过。

## 依赖

在现有 `[project.dependencies]` 上增加：

- `sqlalchemy`
- `psycopg[binary]`
- `pymysql`
- `cryptography`
- `fastapi`
- `uvicorn`

`psycopg[binary]` 带预编译包，Windows 上不必另装 PostgreSQL 客户端库。`cryptography` 是直接依赖：PyMySQL 连接 MySQL 8 默认的 `caching_sha2_password` 时需要它。`uvicorn` 不安装 `[standard]` 扩展。

## 结构

```text
src/uv_demo/
  db.py                 # SQLAlchemy 读写
  web_demo.py           # FastAPI 与 uvicorn
tests/
  docker_db.py          # 仅测试使用的临时容器
  test_db.py
  test_web.py
```

`tests/docker_db.py` 由测试以 `from tests.docker_db import temporary_database` 导入。不把容器辅助函数放进 `src/`。

## 数据库模块

`src/uv_demo/db.py`。

三个库共用下面的 SQL，不使用自增主键：

```sql
CREATE TABLE notes (body VARCHAR(32) NOT NULL)
INSERT INTO notes (body) VALUES (:body)
SELECT body FROM notes
```

插入的值是 `uv-demo`。

| 函数 | 行为 |
|---|---|
| `roundtrip_note(url: str) -> str` | 用 SQLAlchemy 创建引擎，在一个事务里建表、插入、读回 `body`。读回的值用 `str` 返回。`finally` 里 `engine.dispose()`。读回的行不是恰好一行时，`scalar_one()` 的异常直接抛出。 |
| `roundtrip_sqlite() -> str` | 在临时目录里创建 SQLite 文件，用 `sqlalchemy.engine.URL.create("sqlite", database=str(path))` 生成 URL，再调用 `roundtrip_note`。退出临时目录时删除文件。 |

`main()` 在现有打印之后调用 `roundtrip_sqlite()`，并打印 `sqlite=` 接读回的字符串。PostgreSQL 和 MySQL 不进 `main()`。

## Web 模块

`src/uv_demo/web_demo.py`。

模块级 `app = FastAPI()`。`GET /` 返回 `{"message": "uv-demo"}`。

`fetch_local_api() -> dict[str, str]`：

1. 用 `uvicorn.Config(app, host="127.0.0.1", port=0, log_level="warning", access_log=False)` 创建配置。
2. 调用 `config.bind_socket()`，从该套接字读取实际端口。这样在启动前就拿到端口，避免先绑定再关闭造成的端口竞争。
3. 在守护线程里运行 `uvicorn.Server(config).run(sockets=[sock])`。
4. 最多等待 5 秒，直到 `server.started` 为真。超时抛出 `TimeoutError`。
5. 用已有的 `requests` 请求 `GET http://127.0.0.1:{port}/`，超时 5 秒，`raise_for_status()`，返回 `response.json()`。
6. `finally` 里设置 `server.should_exit = True`，并 `join` 线程，最多 5 秒。

不访问公网。

`main()` 在 SQLite 那一行之后调用 `fetch_local_api()`，并打印 `api=` 接返回的字典。

## 临时数据库

`tests/docker_db.py` 提供：

```python
temporary_database(
    image: str,
    environment: dict[str, str],
    container_port: int,
    url_template: str,
    timeout: float = 60,
)
```

这是一个上下文管理器，产出填好主机端口的 SQLAlchemy URL。

步骤：

1. 执行 `docker run -d --rm -p 127.0.0.1::<容器端口>`，每个环境变量单独用 `-e` 传入。不经过 shell，不指定固定容器名。
2. 标准输出是容器 ID。用 `docker port <id> <容器端口>/tcp` 找到以 `127.0.0.1:` 开头的那一行，取最后一段作为主机端口。
3. 用主机端口替换 `url_template` 里的 `{port}`。
4. 在 `timeout` 秒内，每 0.5 秒用一个新的 SQLAlchemy 引擎执行 `SELECT 1`。成功后关闭该引擎，再把 URL 交给调用方。这一步不建表。
5. 退出时，如果已经拿到容器 ID，执行 `docker rm -f <id>`。该命令失败不掩盖原先的异常。

`docker run` 在返回前会先完成镜像拉取。60 秒只计算数据库开始接受 `SELECT 1` 的时间。

| 数据库 | 镜像 | 环境变量 | `url_template` |
|---|---|---|---|
| PostgreSQL | `postgres:16-alpine` | `POSTGRES_USER`、`POSTGRES_PASSWORD`、`POSTGRES_DB` 都是 `uvdemo` | `postgresql+psycopg://uvdemo:uvdemo@127.0.0.1:{port}/uvdemo` |
| MySQL | `mysql:8.4` | `MYSQL_ROOT_PASSWORD` 和 `MYSQL_DATABASE` 都是 `uvdemo`，`MYSQL_ROOT_HOST=%` | `mysql+pymysql://root:uvdemo@127.0.0.1:{port}/uvdemo` |

`MYSQL_ROOT_HOST=%` 是这条 root URL 能从宿主机连进容器的条件。官方镜像默认只允许 root 从容器内部连接。密码只存在这个绑定在 `127.0.0.1` 上的临时容器里。

## 失败行为

- SQL、SQLAlchemy 或驱动出错：异常直接抛出。`engine.dispose()` 和临时目录清理仍然执行。
- 没有 `docker` 命令、Docker 未启动、或镜像拉取失败：子进程异常使对应用例失败，不跳过。
- 60 秒内 `SELECT 1` 没有成功：抛出 `TimeoutError`，并链上最后一次连接异常。
- 容器已经创建时，无论后面的步骤成败，都执行 `docker rm -f`。
- uvicorn 5 秒内没有进入 `started`：抛出 `TimeoutError`。`requests` 的异常直接抛出。服务停止和线程等待仍然执行。

## 测试

普通的 `uv run pytest` 启动这两个容器。不加自定义标记，也不另设一条命令。

| 测试 | Allure feature | 断言 |
|---|---|---|
| `test_db.py` 的 SQLite | `sqlalchemy` | `roundtrip_sqlite() == "uv-demo"` |
| `test_db.py` 的 PostgreSQL | `sqlalchemy`, `psycopg` | 临时库上 `roundtrip_note(url) == "uv-demo"` |
| `test_db.py` 的 MySQL | `sqlalchemy`, `pymysql` | 临时库上 `roundtrip_note(url) == "uv-demo"` |
| `test_web.py` | `fastapi`, `uvicorn` | `fetch_local_api() == {"message": "uv-demo"}` |

用例内部不读取 `allure-results/`。不新增 gitignore 条目：SQLite 文件在临时目录，容器退出时删除。

## README

保持现有五块结构，补两处中文说明。

在「在 Mac 上运行」里，`uv sync` 那一段之后增加：跑 `pytest` 之前本机 Docker 要已经启动；用例拉取 `postgres:16-alpine` 和 `mysql:8.4`，镜像来自 Docker Hub，不经过 Nexus，第一次拉取可能比较慢；`uv run uv-demo` 不启动 Docker，输出里会多出 SQLite 读回的值和 FastAPI 返回的 `message`。

在「在 Windows 上通过 Nexus 拉取」里增加一句：这次新增的 Python 包会在重新锁定后经过 Nexus，Docker 镜像不会。

## 验收

在这台可以访问公网 PyPI、不能访问 Nexus 的 Mac 上：

- `uv sync` 成功，`uv.lock` 包含 `sqlalchemy`、`psycopg`、`psycopg-binary`、`pymysql`、`cryptography`、`fastapi`、`uvicorn`。
- Docker 已启动时，`uv run pytest` 退出码为 0。
- `uv run uv-demo` 退出码为 0，输出里能看到 SQLite 的 `uv-demo` 和接口返回的 `uv-demo`。

不在这台 Mac 上验证 Nexus 缓存，也不验证 Docker 镜像进入 Nexus。

## 不在范围内

- FastAPI 连接 SQLite、PostgreSQL 或 MySQL。
- `httpx`、Flask、Django，以及 `uvicorn[standard]`。
- `testcontainers`，或在 `src/` 里启动容器。
- 通过 Nexus 分发 Docker 镜像。
- 把依赖拆成可选组。
- Docker 不可用时跳过测试。
- 数据库迁移、连接池调优、正式环境的账号口令。
- PostgreSQL、MySQL、SQLite 以外的数据库。
