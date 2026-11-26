# Nexus 基础包最小用例

## 目的

本仓库提供一组最小、可运行的 Python 用例。这台 Mac 用公网 PyPI 安装并跑通这些用例。之后在能访问 Nexus 的 Windows 机器上，针对同一份依赖重新锁定并安装，由 Nexus 的 PyPI 代理缓存这些包及其传递依赖。

用例要真正执行并在本地看到结果：Playwright 打开本地页面，Allure 写出结果文件，解析 XML、JSON、YAML，用 pandas 和 numpy 做一次计算，用 requests 访问本机服务，用 openpyxl 读写单元格。`pyinstaller` 只确认命令可用，并留下可在 Windows 上打包的入口脚本。

## 当前仓库

- 项目名 `uv-demo`，版本 `0.1.0`，`requires-python >= 3.13`。
- 入口脚本 `uv-demo = "uv_demo:main"` 目前只打印一行问候。实现时改为运行下面的非浏览器演示。
- 还没有依赖、测试、锁文件或索引配置。

## 已确认的约束

- 依赖全部放在 `[project.dependencies]`，不拆可选依赖组。一次 `uv sync` 安装全部目标包。
- 仓库不写入 Nexus 地址。默认索引是公网 PyPI。
- Mac 提交对公网 PyPI 生成的 `uv.lock`。
- Windows 要让下载经过 Nexus，必须在设置 `UV_DEFAULT_INDEX` 之后重新锁定。`uv sync` 默认会重新锁定；`--frozen` 和 `--locked` 会沿用锁文件里的公网地址，下载不经过 Nexus。
- Windows 上改写后的 `uv.lock` 不需要提交。
- Playwright 的浏览器本体从 Playwright 的 CDN 安装，不经过 Nexus，也不算作本次要缓存的 Python 包。
- Allure 命令行不是 PyPI 包。用例不要求生成 HTML。
- 不在 Mac 上、也不在测试里构建可执行文件。

## 依赖

`[project.dependencies]` 包含且仅包含：

- `pytest`
- `allure-pytest`
- `playwright`
- `lxml`
- `orjson`
- `pandas`
- `numpy`
- `requests`
- `pyyaml`
- `openpyxl`
- `pyinstaller`

不写版本上限。具体版本由 Mac 上的 `uv lock` 写入 `uv.lock`。

## 结构

两个入口：

- `uv run pytest`：验收入口。配置使它把 Allure 原始结果写到 `allure-results/`。
- `uv run uv-demo`：依次运行不需要浏览器的演示并打印结果。不启动浏览器，不调用 PyInstaller 构建。

```text
src/uv_demo/
  __init__.py           # main()：串起非浏览器演示
  parse.py              # lxml、orjson、pyyaml
  analysis.py           # pandas、numpy
  http_demo.py          # requests 与本机临时 HTTP 服务
  spreadsheet.py        # openpyxl
  browser.py            # Playwright 打开本地 HTML
  packaging_entry.py    # 留给 Windows 上 pyinstaller 的入口
fixtures/
  page.html
  sample.xml
  sample.json
  sample.yaml
tests/
  test_parse.py
  test_analysis.py
  test_http.py
  test_spreadsheet.py
  test_browser.py
  test_packaging.py
```

夹具目录在仓库根目录。测试文件在 `tests/` 下，通过 `Path(__file__).resolve().parents[1] / "fixtures"` 定位。`main()` 位于 `src/uv_demo/__init__.py`，通过 `Path(__file__).resolve().parents[2] / "fixtures"` 定位：`parents[0]` 是包目录，`parents[1]` 是 `src`，`parents[2]` 是仓库根。

## 夹具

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

`fixtures/page.html` 包含 `<h1 id="title">uv-demo</h1>`。页面标题可以同样是 `uv-demo`。用例只断言该 `h1` 的文本。

## 模块契约

函数返回普通的 `dict`、`str` 或 `float`。库自己的异常直接向外抛，不包装成自定义异常类型。

| 模块 | 函数 | 库 | 行为 |
|---|---|---|---|
| `parse.py` | `load_order(path: Path) -> dict` | `lxml` | 返回 `{"id": "1001", "sku": "A1", "qty": 2}`。`id` 与 `sku` 为 `str`，`qty` 为 `int`。 |
| `parse.py` | `load_json(path: Path) -> dict` | `orjson` | 返回 `{"name": "uv-demo", "count": 3}`。 |
| `parse.py` | `load_yaml(path: Path) -> dict` | `pyyaml` | 字段与 JSON 夹具相同。 |
| `analysis.py` | `summarize(values: list[float]) -> dict` | `pandas` 求和，`numpy` 求均值 | `[1, 2, 3, 4]` 返回 `{"sum": 10, "mean": 2.5}`。比较用数值相等，不要求具体的 numpy 标量类型。空列表抛出 `ValueError`。 |
| `http_demo.py` | `fetch_local_ok() -> str` | `requests` | 在 `127.0.0.1` 的临时端口上用标准库启动 HTTP 服务，`GET /` 的正文为 `ok`，返回该正文。超时 5 秒。无论成败都在 `finally` 中关闭服务。不访问公网。 |
| `spreadsheet.py` | `roundtrip_cell(value: str) -> str` | `openpyxl` | 把 `value` 写入临时工作簿的 `A1`，再读回。`finally` 中删除临时文件。 |
| `browser.py` | `read_local_title(path: Path) -> str` | `playwright` | 以无头 Chromium 打开该 HTML 的 `file://` 地址，返回 `#title` 的文本。默认超时 10 秒。`finally` 中关闭浏览器。 |
| `packaging_entry.py` | `main() -> None` | 无第三方库 | 向标准输出打印一行 `uv-demo package entry`。模块含 `if __name__ == "__main__": main()`，以便 PyInstaller 直接冻结该文件。 |

`main()` 依次调用并打印：`load_order`、`load_json`、`load_yaml`、`summarize([1, 2, 3, 4])`、`fetch_local_ok()`、`roundtrip_cell("uv-demo")`。任一步失败则异常冒泡，进程以非 0 退出。

## 失败行为

- 夹具缺失，或 XML、JSON、YAML 无法解析：对应库的异常使调用失败。
- `summarize([])` 抛出 `ValueError`。
- 本地 HTTP 失败：`requests` 的异常直接抛出，临时服务仍会被关闭。
- 未安装 Chromium，或页面上没有 `#title`：Playwright 的异常使对应用例失败。
- `python -m PyInstaller --version` 的退出码不是 0：打包用例失败。

## 测试

`pyproject.toml`：

```toml
[tool.pytest.ini_options]
addopts = "--alluredir=allure-results"
testpaths = ["tests"]
```

每个库一个成功路径用例，并用 Allure 的 feature 标上库名。`summarize` 同时标 `pandas` 和 `numpy`。空列表用例放在 `test_analysis.py`，标 `pandas`。

| 测试 | 断言 |
|---|---|
| `test_parse.py` 中的 lxml 用例 | `load_order` 的三个字段 |
| `test_parse.py` 中的 orjson 用例 | `name == "uv-demo"` 且 `count == 3` |
| `test_parse.py` 中的 pyyaml 用例 | 与 JSON 相同的两个字段 |
| `test_analysis.py` | `summarize([1, 2, 3, 4])` 的和与均值；空列表抛出 `ValueError` |
| `test_http.py` | `fetch_local_ok() == "ok"` |
| `test_spreadsheet.py` | `roundtrip_cell("uv-demo") == "uv-demo"` |
| `test_browser.py` | `read_local_title(page.html) == "uv-demo"` |
| `test_packaging.py` | `main()` 的输出包含 `uv-demo package entry`；`[sys.executable, "-m", "PyInstaller", "--version"]` 退出码为 0 |

用例内部不读取 `allure-results/`。该目录由 pytest 插件在用例结束时写入。

`.gitignore` 在现有规则上增加：

- `allure-results/`
- `allure-report/`
- `*.spec`

`build/` 与 `dist/` 已忽略，PyInstaller 的构建产物沿用这两条。

## README

README 用中文写五块，篇幅保持在能照着做完为止：

1. 这个仓库用最小用例安装并演示一组基础包，便于之后把这些包缓存进 Nexus。
2. Mac：`uv sync`，然后 `uv run playwright install chromium`，然后 `uv run pytest`，然后 `uv run uv-demo`。
3. 可选 HTML 报告：本机已安装 Allure 命令行时，执行 `allure generate allure-results -o allure-report`。没有该命令行不影响测试。
4. Windows 拉取：

```powershell
$env:UV_DEFAULT_INDEX = "<Nexus 的 PyPI simple 地址>"
uv lock
uv sync
```

说明 `--frozen` 与 `--locked` 不会把下载转到 Nexus，以及改写后的锁文件不必提交。

5. Windows 上可选的 exe 构建（测试不执行）：

```powershell
uv run pyinstaller --onefile --name uv-demo-entry src/uv_demo/packaging_entry.py
```

产物为 `dist/uv-demo-entry.exe`。

## 验收

在这台可以访问公网 PyPI、不能访问 Nexus 的 Mac 上：

- `uv sync` 成功，并生成可提交的 `uv.lock`。
- `uv run playwright install chromium` 之后，`uv run pytest` 退出码为 0。
- `allure-results/` 里至少有一个 `*-result.json`。
- `uv run uv-demo` 退出码为 0，输出里能看到订单字段、`uv-demo`、和 `10`、均值 `2.5`、正文 `ok`。

不在这台 Mac 上验证 Nexus 缓存或 exe。

## 不在范围内

- 把 Nexus 地址写进仓库或配置文件。
- 通过 Nexus 分发 Chromium 或其他浏览器本体。
- 把 Allure HTML 报告作为测试失败条件。
- 在测试或 Mac 验收里运行 PyInstaller 构建。
- 约定清单之外的第三方包。
- 访问公网业务页面或公网 HTTP API。
