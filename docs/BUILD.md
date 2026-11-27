# 构建与发布

## 环境

- Windows 10/11 64 位。
- Python 3.11–3.14，推荐 3.13 x64。
- Inno Setup 6（仅构建安装器需要）。
- 无需 .NET、Node.js、Visual Studio 或全局 Python 包。

## 一键构建

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build.ps1
```

脚本会：

1. 在 `.venv` 创建隔离环境并安装开发依赖。
2. 运行 pytest 和 Python 编译检查，失败即停止。
3. 使用 `packaging/Rename.spec` 生成 onedir 应用。
4. 检查 `Rename.exe` 和 `_internal` 依赖数量。
5. 调用 Inno Setup 生成图形化安装器。
6. 生成 SHA-256 校验文件。

常用参数：

```powershell
# 只构建 onedir 应用，不编译安装器
.\scripts\build.ps1 -SkipInno

# CI 已安装依赖和完成测试时跳过重复步骤
.\scripts\build.ps1 -NoBootstrap -SkipTests

# 构建指定版本
.\scripts\build.ps1 -Version 2.1.0
```

不要在项目源码目录中手工放置凭据。代码签名证书应保存在受保护的本地或 CI 密钥存储中。

## 安装器能力

`installer/Rename.iss` 提供：

- 标准图形化安装向导和许可协议。
- 当前用户或所有用户安装模式。
- 自定义安装位置，默认使用标准 Program Files/用户应用目录。
- 可选开始菜单和桌面快捷方式。
- 完成页启动软件。
- 标准 Windows 卸载入口。
- 升级时清理旧 `_internal`，避免遗留不兼容模块。
- 不在安装目录保存用户配置；卸载不删除 `%LOCALAPPDATA%\RenameTool`。

## 手工分两步构建

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean packaging\Rename.spec
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /DAppVersion=2.0.0 installer\Rename.iss
```

## GitHub Releases

### 自动发布（推荐）

1. 将源码推送到 `https://github.com/YJH9999/Rename` 的默认分支。
2. 在 GitHub 仓库设置中确认 Actions 具有 `Read and write permissions`。
3. 同步更新版本号与 `CHANGELOG.md` 后创建并推送标签：

   ```powershell
   git tag -a v2.0.0 -m "Rename 2.0.0"
   git push origin v2.0.0
   ```

4. `.github/workflows/release.yml` 会测试、构建并上传 `Rename-Setup-*.exe` 和 `SHA256SUMS.txt` 到同名 Release。
5. 检查 Release 页面，可编辑发布说明后正式发布。

工作流只使用平台自动提供的 `GITHUB_TOKEN`，无需把 PAT 写进文件。

### 手工发布本地安装包

```powershell
gh auth login
gh release create v2.0.0 release\Rename-Setup-2.0.0.exe release\SHA256SUMS.txt --title "Rename 2.0.0" --notes-file CHANGELOG.md
```

若标签已存在，可先 `gh release view v2.0.0` 检查，再用 `gh release upload --clobber` 更新产物。

## 代码签名（可选）

当前构建不伪造数字签名，因此 SmartScreen 可能提示“未知发布者”。公开分发建议使用受信任代码签名证书。签名命令和证书密码不要提交到仓库，可在受控 CI 环境中对安装器执行 `signtool sign`。
