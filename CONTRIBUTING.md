# 贡献指南

## 开发环境

1. Fork 并克隆仓库。
2. 创建虚拟环境，安装 `requirements-dev.txt`。
3. 修改后运行 `python -m pytest` 和 `python -m compileall -q src launcher.py tests`。
4. 涉及界面时在 Windows 桌面会话运行 `python scripts\smoke_gui.py`。

## 修改原则

- 文件执行逻辑放在 `core`，不要在按钮回调中堆叠文件系统操作。
- 核心代码保持无 GUI 依赖，预览函数不得修改磁盘。
- 工作线程不得直接调用 Tk 控件，统一使用 `_post()`。
- 新规则必须提供默认值、参数验证、处理逻辑、翻译和测试。
- 不引入遥测、网络上传或与批量重命名无关的依赖。
- 不提交 `.venv`、`build`、`dist`、`release`、日志或签名私钥。

## 提交与发布

请使用聚焦的提交和清晰的说明。版本发布前同步更新 `src/rename_app/__init__.py`、`pyproject.toml`、安装器版本参数默认值以及 `CHANGELOG.md`。
