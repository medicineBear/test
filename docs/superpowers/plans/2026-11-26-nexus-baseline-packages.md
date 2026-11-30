# Nexus 基础包最小用例 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `uv-demo` 里加上一组会真正运行的最小用例，使一次 `uv sync` 安装 pytest、Allure、Playwright、XML/JSON/YAML、pandas/numpy、requests、openpyxl 和 pyinstaller，并在这台 Mac 上跑通。

**Architecture:** 每个库一个小函数，放在 `src/uv_demo/` 的独立模块里。`tests/` 里每个库一个成功路径用例，调用这些函数并断言固定结果。`uv run pytest` 写出 `allure-results/`。`uv run uv-demo` 只串起不需要浏览器的函数。PyInstaller 只检查版本并留下入口脚本，不在测试里构建。

**Tech Stack:** Python 3.13、uv、pytest、allure-pytest、playwright、lxml、orjson、pyyaml、pandas、numpy、requests、openpyxl、pyinstaller。

**Spec:** `docs/superpowers/specs/2026-11-26-nexus-baseline-packages-design.md`

---

## 文件职责

| 文件 | 职责 |
|---|---|
| `pyproject.toml` | 声明全部依赖和 pytest 的 `--alluredir` |
| `uv.lock` | Mac 对公网 PyPI 的锁定结果，提交 |
| `.gitignore` | 忽略 Allure 输出和 PyInstaller spec |
| `fixtures/sample.xml` | lxml 的固定订单 |
| `fixtures/sample.json` | orjson 的固定文档 |
| `fixtures/sample.yaml` | pyyaml 的固定文档 |
| `fixtures/page.html` | Playwright 打开的本地页面 |
| `src/uv_demo/parse.py` | 读取 XML、JSON、YAML |
| `src/uv_demo/analysis.py` | pandas 求和，numpy 求均值 |
| `src/uv_demo/http_demo.py` | 本机临时 HTTP 服务加 requests |
| `src/uv_demo/spreadsheet.py` | openpyxl 单元格往返 |
| `src/uv_demo/browser.py` | 无头 Chromium 读取本地标题 |
| `src/uv_demo/packaging_entry.py` | 将来交给 PyInstaller 的入口 |
| `src/uv_demo/__init__.py` | `main()` 串起非浏览器演示 |
| `tests/test_*.py` | 上表各函数的断言 |
| `README.md` | Mac 运行步骤、可选 Allure HTML、Windows 的 Nexus 重新锁定、可选 exe 命令 |

不要新增 spec 文件清单之外的测试文件。不要为 `pytest` 或 `allure-pytest` 单独写成功路径测试。不要把 Nexus 地址写进仓库。不要运行 `pyinstaller` 构建，也不要执行 `uv sync --frozen` 或 `uv sync --locked`。

仓库里规格文档已经提交。`.gitignore`、`.python-version`、`README.md`、`pyproject.toml`、`src/` 仍未跟踪。任务 1 把这些项目文件和 `uv.lock` 一起提交。

实现时遵循 @test-driven-development。除任务 1 的环境准备外，先写失败测试，再写实现。

## Task 1: 声明依赖并忽略生成物

**Files:**
- Modify: `pyproject.toml`
- Modify: `.gitignore`
- Create: `uv.lock`（由 `uv add` 生成）
- Commit also: `.python-version`、`README.md`、`src/uv_demo/__init__.py`

- [ ] **Step 1: 把十一个包加入项目依赖**

在仓库根目录执行。不要加 `--dev`。不要写版本上限。`uv add` 自己写入的下限可以保留。

```bash
uv add pytest allure-pytest playwright lxml orjson pandas numpy requests pyyaml openpyxl pyinstaller
```

Expected: 退出码 0。`pyproject.toml` 的 `[project].dependencies` 同时包含这十一个名字：`pytest`、`allure-pytest`、`playwright`、`lxml`、`orjson`、`pandas`、`numpy`、`requests`、`pyyaml`、`openpyxl`、`pyinstaller`。生成 `uv.lock`。

- [ ] **Step 2: 写入 pytest 配置**

在 `pyproject.toml` 末尾追加：

```toml
[tool.pytest.ini_options]
addopts = "--alluredir=allure-results"
testpaths = ["tests"]
```

保留现有的 `[project.scripts]`：`uv-demo = "uv_demo:main"`。不要增加索引配置。

- [ ] **Step 3: 扩展 `.gitignore`**

在文件末尾追加：

```gitignore
# Test reports and PyInstaller spec files
allure-results/
allure-report/
*.spec
```

保留已有的 `build/` 和 `dist/`。

- [ ] **Step 4: 确认依赖可以导入**

```bash
uv run python -c "import allure, lxml, numpy, openpyxl, orjson, pandas, playwright, pytest, requests, yaml"
uv run python -m PyInstaller --version
```

Expected: 第一行退出码 0。第二行退出码 0，并打印 PyInstaller 版本号。

- [ ] **Step 5: Commit**

```bash
git add .gitignore .python-version README.md pyproject.toml uv.lock src
git commit -m "$(cat <<'EOF'
把基础包声明为项目依赖。

一次 uv sync 需要装齐这些库，锁文件记录 Mac 上对公网 PyPI 的解析结果。

EOF
)"
```

## Task 2: XML、JSON 和 YAML

**Files:**
- Create: `fixtures/sample.xml`
- Create: `fixtures/sample.json`
- Create: `fixtures/sample.yaml`
- Create: `tests/test_parse.py`
- Create: `src/uv_demo/parse.py`
- Test: `tests/test_parse.py`

- [ ] **Step 1: 写失败测试**

创建 `tests/test_parse.py`：

```python
from pathlib import Path

import allure

from uv_demo.parse import load_json, load_order, load_yaml

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


@allure.feature("lxml")
def test_lxml_reads_order() -> None:
    order = load_order(FIXTURES / "sample.xml")
    assert order == {"id": "1001", "sku": "A1", "qty": 2}


@allure.feature("orjson")
def test_orjson_reads_document() -> None:
    document = load_json(FIXTURES / "sample.json")
    assert document == {"name": "uv-demo", "count": 3}


@allure.feature("pyyaml")
def test_yaml_reads_document() -> None:
    document = load_yaml(FIXTURES / "sample.yaml")
    assert document == {"name": "uv-demo", "count": 3}
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_parse.py -v
```

Expected: 非 0 退出。错误含 `ModuleNotFoundError: No module named 'uv_demo.parse'`。

- [ ] **Step 3: 写夹具和最小实现**

`fixtures/sample.xml`：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<order id="1001">
  <item sku="A1" qty="2"/>
</order>
```

`fixtures/sample.json`：

```json
{"name": "uv-demo", "count": 3}
```

`fixtures/sample.yaml`：

```yaml
name: uv-demo
count: 3
```

`src/uv_demo/parse.py`：

```python
from pathlib import Path

import orjson
import yaml
from lxml import etree


def load_order(path: Path) -> dict[str, str | int]:
    root = etree.parse(path).getroot()
    item = root.find("item")
    return {
        "id": root.get("id"),
        "sku": item.get("sku"),
        "qty": int(item.get("qty")),
    }


def load_json(path: Path) -> dict[str, str | int]:
    return orjson.loads(path.read_bytes())


def load_yaml(path: Path) -> dict[str, str | int]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))
```

夹具缺失或内容无法解析时，让 `lxml`、`orjson`、`pyyaml` 的异常直接抛出。不要加自定义异常。

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_parse.py -v
```

Expected: 3 passed。

- [ ] **Step 5: Commit**

```bash
git add fixtures/sample.xml fixtures/sample.json fixtures/sample.yaml tests/test_parse.py src/uv_demo/parse.py
git commit -m "$(cat <<'EOF'
用夹具锁定 XML、JSON 和 YAML 的读取结果。

三个解析库各自返回一份固定文档，安装后就能证明包可用。

EOF
)"
```

## Task 3: pandas 与 numpy

**Files:**
- Create: `src/uv_demo/analysis.py`
- Create: `tests/test_analysis.py`
- Test: `tests/test_analysis.py`

- [ ] **Step 1: 写失败测试**

创建 `tests/test_analysis.py`：

```python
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
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_analysis.py -v
```

Expected: 非 0 退出。错误含 `ModuleNotFoundError: No module named 'uv_demo.analysis'`。

- [ ] **Step 3: 写最小实现**

创建 `src/uv_demo/analysis.py`：

```python
import numpy as np
import pandas as pd


def summarize(values: list[float]) -> dict[str, float]:
    if not values:
        raise ValueError("values must not be empty")
    series = pd.Series(values, dtype="float64")
    return {
        "sum": float(series.sum()),
        "mean": float(np.mean(series.to_numpy())),
    }
```

返回普通 `float`。`10.0 == 10` 满足规格里的数值相等。

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_analysis.py -v
```

Expected: 2 passed。

- [ ] **Step 5: Commit**

```bash
git add src/uv_demo/analysis.py tests/test_analysis.py
git commit -m "$(cat <<'EOF'
用 pandas 与 numpy 计算固定的和与均值。

空输入直接拒绝，避免把 NaN 当成有效结果。

EOF
)"
```

## Task 4: requests 与本机 HTTP

**Files:**
- Create: `src/uv_demo/http_demo.py`
- Create: `tests/test_http.py`
- Test: `tests/test_http.py`

- [ ] **Step 1: 写失败测试**

创建 `tests/test_http.py`：

```python
import allure

from uv_demo.http_demo import fetch_local_ok


@allure.feature("requests")
def test_requests_reads_local_server() -> None:
    assert fetch_local_ok() == "ok"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_http.py -v
```

Expected: 非 0 退出。错误含 `ModuleNotFoundError: No module named 'uv_demo.http_demo'`。

- [ ] **Step 3: 写最小实现**

创建 `src/uv_demo/http_demo.py`：

```python
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import requests


class _OkHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = b"ok"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def fetch_local_ok() -> str:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _OkHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        response = requests.get(f"http://127.0.0.1:{port}/", timeout=5)
        response.raise_for_status()
        return response.text
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
```

只监听 `127.0.0.1`。不要请求任何公网地址。`requests` 失败时异常直接抛出，`finally` 仍关闭服务。

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_http.py -v
```

Expected: 1 passed。

- [ ] **Step 5: Commit**

```bash
git add src/uv_demo/http_demo.py tests/test_http.py
git commit -m "$(cat <<'EOF'
用本机临时服务演示 requests。

请求不离开本机，安装后的用例不依赖公网 HTTP。

EOF
)"
```

## Task 5: openpyxl

**Files:**
- Create: `src/uv_demo/spreadsheet.py`
- Create: `tests/test_spreadsheet.py`
- Test: `tests/test_spreadsheet.py`

- [ ] **Step 1: 写失败测试**

创建 `tests/test_spreadsheet.py`：

```python
import allure

from uv_demo.spreadsheet import roundtrip_cell


@allure.feature("openpyxl")
def test_openpyxl_roundtrip() -> None:
    assert roundtrip_cell("uv-demo") == "uv-demo"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_spreadsheet.py -v
```

Expected: 非 0 退出。错误含 `ModuleNotFoundError: No module named 'uv_demo.spreadsheet'`。

- [ ] **Step 3: 写最小实现**

创建 `src/uv_demo/spreadsheet.py`：

```python
import tempfile
from pathlib import Path

from openpyxl import Workbook, load_workbook


def roundtrip_cell(value: str) -> str:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "cell.xlsx"
        workbook = Workbook()
        workbook.active["A1"] = value
        workbook.save(path)
        workbook.close()
        loaded = load_workbook(path)
        try:
            return str(loaded.active["A1"].value)
        finally:
            loaded.close()
```

临时目录由 `TemporaryDirectory` 在退出 `with` 时删除。不要把 xlsx 写进仓库。

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_spreadsheet.py -v
```

Expected: 1 passed。

- [ ] **Step 5: Commit**

```bash
git add src/uv_demo/spreadsheet.py tests/test_spreadsheet.py
git commit -m "$(cat <<'EOF'
用 openpyxl 把单元格写入临时工作簿再读回。

结果只留在临时目录，仓库不保存二进制表格。

EOF
)"
```

## Task 6: PyInstaller 入口

**Files:**
- Create: `src/uv_demo/packaging_entry.py`
- Create: `tests/test_packaging.py`
- Test: `tests/test_packaging.py`

- [ ] **Step 1: 写失败测试**

创建 `tests/test_packaging.py`：

```python
import subprocess
import sys

import allure

from uv_demo.packaging_entry import main


@allure.feature("pyinstaller")
def test_packaging_entry_prints_banner(capsys: object) -> None:
    main()
    captured = capsys.readouterr()
    assert "uv-demo package entry" in captured.out


@allure.feature("pyinstaller")
def test_pyinstaller_version() -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--version"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_packaging.py -v
```

Expected: 非 0 退出。错误含 `ModuleNotFoundError: No module named 'uv_demo.packaging_entry'`。

- [ ] **Step 3: 写最小实现**

创建 `src/uv_demo/packaging_entry.py`：

```python
def main() -> None:
    print("uv-demo package entry")


if __name__ == "__main__":
    main()
```

不要在本任务或任何测试里执行 `pyinstaller --onefile` 或其他构建命令。

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_packaging.py -v
```

Expected: 2 passed。

- [ ] **Step 5: Commit**

```bash
git add src/uv_demo/packaging_entry.py tests/test_packaging.py
git commit -m "$(cat <<'EOF'
留下 PyInstaller 入口并只检查命令可用。

真正打出 exe 留到 Windows，测试不运行构建。

EOF
)"
```

## Task 7: Playwright 本地页面

**Files:**
- Create: `fixtures/page.html`
- Create: `src/uv_demo/browser.py`
- Create: `tests/test_browser.py`
- Test: `tests/test_browser.py`

- [ ] **Step 1: 写失败测试**

创建 `tests/test_browser.py`：

```python
from pathlib import Path

import allure

from uv_demo.browser import read_local_title

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


@allure.feature("playwright")
def test_playwright_reads_local_title() -> None:
    title = read_local_title(FIXTURES / "page.html")
    assert title == "uv-demo"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_browser.py -v
```

Expected: 非 0 退出。错误含 `ModuleNotFoundError: No module named 'uv_demo.browser'`。此时还不要安装 Chromium。

- [ ] **Step 3: 写页面和最小实现**

`fixtures/page.html`：

```html
<!DOCTYPE html>
<html lang="zh-Hans">
  <head>
    <meta charset="utf-8" />
    <title>uv-demo</title>
  </head>
  <body>
    <h1 id="title">uv-demo</h1>
  </body>
</html>
```

`src/uv_demo/browser.py`：

```python
from pathlib import Path

from playwright.sync_api import sync_playwright


def read_local_title(path: Path) -> str:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.set_default_timeout(10_000)
            page.goto(path.resolve().as_uri())
            return page.locator("#title").inner_text()
        finally:
            browser.close()
```

使用 `file://`。不要打开公网地址。未安装 Chromium 或找不到 `#title` 时，让 Playwright 的异常直接抛出。

- [ ] **Step 4: 安装 Chromium 并确认测试通过**

浏览器本体来自 Playwright 的 CDN，不是 PyPI 包。

```bash
uv run playwright install chromium
uv run pytest tests/test_browser.py -v
```

Expected: 安装命令退出码 0。pytest 为 1 passed。

- [ ] **Step 5: Commit**

只提交页面、实现和测试。不要提交浏览器缓存。

```bash
git add fixtures/page.html src/uv_demo/browser.py tests/test_browser.py
git commit -m "$(cat <<'EOF'
用无头 Chromium 读取本地页面标题。

页面放在仓库里，用例不访问业务网站。

EOF
)"
```

## Task 8: 命令行演示、README 和总验收

**Files:**
- Modify: `src/uv_demo/__init__.py`
- Modify: `README.md`

- [ ] **Step 1: 替换 `main()`**

把 `src/uv_demo/__init__.py` 整文件替换为：

```python
from pathlib import Path

from uv_demo.analysis import summarize
from uv_demo.http_demo import fetch_local_ok
from uv_demo.parse import load_json, load_order, load_yaml
from uv_demo.spreadsheet import roundtrip_cell


def main() -> None:
    fixtures = Path(__file__).resolve().parents[2] / "fixtures"
    order = load_order(fixtures / "sample.xml")
    document = load_json(fixtures / "sample.json")
    config = load_yaml(fixtures / "sample.yaml")
    stats = summarize([1, 2, 3, 4])
    body = fetch_local_ok()
    cell = roundtrip_cell("uv-demo")
    print(f"order={order}")
    print(f"json={document}")
    print(f"yaml={config}")
    print(f"summary={stats}")
    print(f"http={body}")
    print(f"cell={cell}")
```

`parents[2]` 是仓库根。不要在 `main()` 里调用 `read_local_title` 或 PyInstaller。任何一步抛出的异常都不要捕获。

- [ ] **Step 2: 写 README**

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

## 在 Windows 上打包 exe

测试不会执行这一步。在 Windows 上可以运行：

```powershell
uv run pyinstaller --onefile --name uv-demo-entry src/uv_demo/packaging_entry.py
```

产物为 `dist/uv-demo-entry.exe`。
````

- [ ] **Step 3: 跑完全部验收**

```bash
uv sync
uv run playwright install chromium
uv run pytest
find allure-results -name '*-result.json' -print
uv run uv-demo
```

Expected:

- `uv sync` 退出码 0。
- `uv run pytest` 退出码 0，10 passed。
- `find` 至少打印一个 `*-result.json` 路径。
- `uv run uv-demo` 退出码 0。输出同时包含 `1001`、`A1`、`uv-demo`、`2.5`、`http=ok`，以及 `summary=` 那一行里的 `10`。

不要为了验收去生成 Allure HTML，也不要构建 exe。

- [ ] **Step 4: Commit**

确认 `git status` 没有 `allure-results/`、`allure-report/`、`dist/` 或 `*.spec`。

```bash
git add src/uv_demo/__init__.py README.md
git commit -m "$(cat <<'EOF'
串起命令行演示并写上 Mac 与 Windows 的运行步骤。

Windows 需要重新锁定才能让 Nexus 缓存这些包，冻结的锁文件不会。

EOF
)"
```
