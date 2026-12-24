# 已有应用迁移与排错

## 已手动安装

先退出应用并备份重要设置。用 `brew info --installed --cask --json=v2` 查看 Homebrew 当前记录。已经由其他 Tap 管理的同名程序请先确定来源，避免重复管理。整套安装不会自动接管手动安装的应用。

### Filee

若当前应用与目标 DMG 的内容完全一致，可尝试：

```sh
brew install --cask --adopt threadonium/tap/filee
```

如果报告应用不一致，请先将原 Filee.app 移至独立的备份目录，再执行普通安装。确认新版本能打开且设置正常后再决定如何处理备份。无需清除用户数据。不要使用强制覆盖。

上游提供的 DMG 是图形应用，未附带 filee 命令。当前版本尚未通过 Apple 公证。若首次打开被拦截，在确认发布者和文件来源可信后，可按[项目说明](https://github.com/KnifeLemon/Filee#readme)在系统设置 → 隐私与安全性中单独允许打开。不要关闭 Gatekeeper。更新后全局手势不可用时检查辅助功能权限。

### Sapphire

```sh
pkgutil --pkg-info com.cshariq.sapphire
pkgutil --files com.cshariq.sapphire
```

PKG 由系统安装器管理，无法用 `--adopt` 接管。若已安装同一版本，可等 Tap 提供较新版本后再迁移。确认上游支持原地升级并备份后，运行 `brew install --cask threadonium/tap/sapphire`，它会以管理员权限运行安装器并可能覆盖旧应用。若系统安装器拒绝升级，请按上游卸载流程处理旧版后重试。不要手动删除安装凭据。

## 常见情况

| 现象 | 处理 |
|---|---|
| 找不到 myapps | 更新 Homebrew，确认 `brew tap` 包含 threadonium/tap，执行 `brew trust --command threadonium/tap/myapps` |
| 更新时提示应用正在运行 | 保存工作并退出应用后重试。避免同时使用应用自带更新和 Homebrew 更新 |
| 系统版本或架构不匹配 | 比较 `sw_vers -productVersion`、`uname -m`、上游系统要求和 Homebrew 支持情况 |
| 0 assets 或多个候选 | 使用 inspect 检查标签、架构和文件名，修改对应匹配规则。若附件尚未上传完毕，请等待后重试 |
| 校验失败或同版本被重新上传 | 停用该次安装，核查发布记录和作者说明。等待新的可信版本。不要关闭校验、手改摘要或删除版本记录来绕过检查 |
| 任务失败或只发布部分项目 | 查看 Actions 的 plan 日志和各架构 verify 日志。修复后手动重新运行，必要时勾选 verify |
| 需要回退 | 本地审阅历史提交，恢复对应配置、Cask、版本记录和 README 表格，先将有问题的项目从自动检查中移出并保留已知可信的 Cask。确认上游仍提供原文件。降级前备份数据并检查格式兼容性 |

常规卸载请使用 `brew uninstall --cask threadonium/tap/<软件名>`，把占位符替换为实际 token。默认不执行清除用户偏好和缓存的操作。
