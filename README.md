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
