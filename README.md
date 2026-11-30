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

默认的 `uv run pytest` 会跑到这些插件用例：

- `tests/test_pytest_playwright.py`：用 `pytest-playwright` 提供的 `page` 打开 `fixtures/page.html`。
- `tests/test_rerunfailures.py`：`@pytest.mark.flaky(reruns=1)`，第一次断言失败后重跑并通过。
- `tests/test_xdist.py`：读取 `worker_id`。不加 `-n` 时是 `master`。

也可以单独这样跑：

```bash
uv run pytest -n auto
uv run pytest --reruns 1
```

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
