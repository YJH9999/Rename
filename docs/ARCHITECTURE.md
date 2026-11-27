# 模块组织与调用关系

## 目录结构

```text
src/rename_app/
├── __main__.py           # 命令行参数、恢复检查、应用生命周期
├── launcher.py           # 位于仓库根目录，统一源码/PyInstaller 入口
├── config.py             # 配置校验、默认值、原子持久化
├── constants.py          # 版本无关常量、冻结资源定位
├── i18n.py               # 四语言文本、规则摘要
├── logging_config.py     # 受限大小滚动日志
├── paths.py              # 用户数据目录，测试环境可覆盖
├── presets.py            # 预设导入、导出和持久化
├── storage.py            # 原子 JSON 写入
├── core/
│   ├── models.py         # FileItem、PlanItem、结果数据类
│   ├── rules.py          # 规则默认值、验证、纯文本处理管道
│   ├── scanner.py        # 文件枚举、筛选、自然排序
│   ├── planner.py        # 无副作用的计划和冲突检测
│   ├── operations.py     # 两阶段执行、回滚、事务恢复
│   └── history.py        # 撤销日志，兼容旧版格式
└── ui/
    ├── main_window.py    # 主窗口、工作线程、事件队列
    ├── dialogs.py        # 规则、设置、帮助对话框
    └── styles.py         # 统一配色、字体和 Treeview 样式
```

## 调用流程

```text
Rename.exe / launcher.py
        │
        ▼
rename_app.__main__
        ├── recover_transactions()  # 恢复异常中断的批次
        └── RenameWindow
                ├── list_files()    # 后台扫描
                ├── build_plan()    # 后台预览，不写文件
                │       └── validate_rules() / apply_pipeline()
                ├── execute_plan()  # 后台执行
                │       └── transaction journal
                └── HistoryStore    # 成功后保存撤销记录
```

UI 不直接依赖具体文件操作细节；核心模块不导入 CustomTkinter，可独立测试。所有文件系统写入集中于 `operations.py` 和持久化层，规则计算是纯函数式处理。

## 线程模型

Tk 控件只能由主线程访问。扫描、预览、执行和撤销在工作线程运行；工作线程通过 `RenameWindow._post()` 把回调放入 `queue.Queue`，主线程 `_drain_events()` 每 50 ms 消费。扫描和预览带有递增代数，过期结果会被丢弃。

## 执行安全

1. 预检源文件、重复源/目标和外部目标占用。
2. 在 `%LOCALAPPDATA%\RenameTool\transactions` 创建原子事务日志。
3. 所有源文件先改为同目录随机临时名。
4. 临时文件再改为目标名；每一步更新事务状态。
5. 任一操作失败或用户取消时，先撤走已提交目标，再恢复临时文件，支持交换文件名。
6. 成功后才创建撤销日志并删除事务日志；启动时恢复未完成事务。

回滚是尽力而为，而不是跨文件系统的绝对 ACID 保证。杀毒软件、文件锁、断网盘或人工并发修改仍可能要求人工恢复，因此错误和事务日志不会被静默删除。

## 安装后的多文件结构

PyInstaller 使用 `COLLECT`（onedir），不是 `onefile`：

```text
Rename/
├── Rename.exe              # 统一主入口
├── _internal/
│   ├── python313.dll       # Python 运行时
│   ├── base_library.zip
│   ├── rename_app/         # 包资源与第三方模块数据
│   ├── customtkinter/
│   └── *.pyd / *.dll       # Tk、SSL 等依赖库
└── README.md / LICENSE     # 安装器附加的说明和许可证
```

`Rename.exe` 负责引导冻结 Python 环境并调用 `rename_app.__main__:main`；核心模块、UI、依赖和资源共同实现功能。不要把 `_internal` 中的文件移走。
