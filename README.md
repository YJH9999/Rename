# Rename 批量重命名工具

[![Release](https://img.shields.io/github/v/release/YJH9999/Rename)](https://github.com/YJH9999/Rename/releases)
[![Tests and installer](https://github.com/YJH9999/Rename/actions/workflows/release.yml/badge.svg)](https://github.com/YJH9999/Rename/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Rename 是一款面向 Windows 的桌面批量重命名工具。它只修改文件名，不修改文件内容，并提供实时预览、冲突检测、事务回滚和撤销历史。

## 下载与安装

1. 打开 [GitHub Releases](https://github.com/YJH9999/Rename/releases/latest)。
2. 下载 `Rename-Setup-x.y.z.exe` 和对应的 `SHA256SUMS.txt`。
3. 运行安装器，按图形化向导选择安装模式、安装位置以及桌面/开始菜单快捷方式。
4. 从开始菜单或桌面启动 **Rename**。

支持 Windows 10/11 64 位。安装包内已包含 Python 运行时和全部依赖，目标电脑无需安装 Python。程序采用多文件 `onedir` 结构，不是把全部内容塞进一个独立 exe。

### 校验安装包

在 PowerShell 中进入下载目录：

```powershell
Get-FileHash .\Rename-Setup-2.0.0.exe -Algorithm SHA256
```

将输出与 `SHA256SUMS.txt` 中对应条目比较。

## 使用方法

1. **选择目录**：点击“浏览”，或粘贴目录路径后按 Enter。
2. **筛选文件**：按文件名、扩展名过滤；可选包含子文件夹和隐藏文件。
3. **添加规则**：右侧支持 17 种规则，按列表顺序执行，可编辑、复制、删除和调整顺序。
4. **检查预览**：绿色表示将变化，红色表示错误或冲突。存在错误时不能执行。
5. **执行**：确认后程序会再次检查源文件、目标文件和冲突，再用临时名称分两阶段完成。
6. **撤销**：点击“撤销上次操作”可恢复最近一个完整批次。

常用规则包括：前缀/后缀、指定位置插入、文本或正则替换、删除字符/数字/英文字母/符号、截取名称、大小写、序号、文件时间和扩展名处理。

### 规则预设

- 将当前规则命名保存，下次直接应用。
- 预设可导出为 JSON，也可从 JSON 导入。
- “导出预览”会生成带 UTF-8 BOM 的 CSV，方便用 Excel 审核。

### 快捷键

| 快捷键 | 功能 |
|---|---|
| `Ctrl+O` | 选择文件夹 |
| `F5` | 刷新 |
| `Ctrl+A` | 全选当前筛选结果 |
| `Ctrl+Enter` | 执行重命名 |
| `Ctrl+Z` | 撤销上次操作 |
| `Delete` | 删除选中的规则 |

## 数据位置与安全性

设置、预设、撤销记录、事务恢复记录和日志默认保存在：

```text
%LOCALAPPDATA%\RenameTool\
├── config.json
├── presets.json
├── undo\
├── transactions\
└── logs\
```

卸载程序默认保留这些用户数据。软件不收集遥测、不访问远程服务，也不需要网络连接。

> 即使具备回滚与撤销功能，仍建议先在小批文件上验证规则，并备份重要文件。外部程序同时改动同一目录时，操作可能失败或需要人工检查。

## 从源码运行

要求 Python 3.11–3.14（已在本机 Python 3.13 验证）。

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python launcher.py
```

也可使用 `python -m pip install -e .`，然后运行 `python -m rename_app` 或 `rename-tool-gui`。

## 测试与验证

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
python scripts\smoke_gui.py
python -m compileall -q src launcher.py tests
```

- `pytest` 覆盖规则、自然排序、冲突、扩展名、交换名称、回滚、取消、崩溃恢复、撤销、配置和预设。
- `smoke_gui.py` 在隔离的临时目录中启动真实窗口，验证扫描、规则预览与列表渲染，不处理用户文件。

## 构建 Windows 安装包

安装 [Inno Setup 6](https://jrsoftware.org/isinfo.php)，然后执行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build.ps1
```

产物：

```text
dist\Rename\Rename.exe                 # 主入口，依赖同目录及 _internal 中的模块
release\Rename-Setup-2.0.0.exe        # 图形化安装程序
release\SHA256SUMS.txt
```

详细构建和发布方法见 [docs/BUILD.md](docs/BUILD.md)，目录与模块说明见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。

## 发布

推送 `v2.0.0` 形式的标签后，GitHub Actions 会运行测试、构建 onedir 程序和安装器，并把安装包及校验文件上传到对应 Release：

```powershell
git tag -a v2.0.0 -m "Rename 2.0.0"
git push origin v2.0.0
```

发布流程使用 GitHub 内置 `GITHUB_TOKEN`，仓库中不需要保存个人访问令牌。

## 许可证

[MIT License](LICENSE)
