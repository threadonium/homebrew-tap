# 自动更新

[Update tap](https://github.com/threadonium/homebrew-tap/actions/workflows/update.yml) 在主分支运行。推送 apps、scripts 或更新工作流的改动也会触发检查。只更新文档不会触发安装。

## 改时间

编辑 [.github/workflows/update.yml](../.github/workflows/update.yml) 的 schedule，提交到 main 即生效。以下配置按上海时间每天 08:17 执行。

```yaml
schedule:
  - cron: '17 8 * * *'
    timezone: Asia/Shanghai
```

例如将 cron 改为 `17 */6 * * *` 就会每六小时检查一次。GitHub 的调度时间可能延迟。公开仓库连续 60 天没有活动时定时任务可能被停用，进入 Actions → Update tap → Enable workflow 恢复。[调度规则](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

## 手动触发

打开 Actions → Update tap → Run workflow，选择 main。app 留空检查全部，填写 filee 则只检查它。勾选 dry_run 可禁止发布。勾选 verify 会重新下载并测试已发布版本，建议首次排查时两个都选。命令行等价示例：

```sh
gh workflow run update.yml --ref main -f app=filee -f dry_run=true -f verify=true
gh run list --workflow update.yml
```

## 发布条件

1. 从 GitHub Releases latest 读取非草稿的稳定版。新版本下载到临时环境并计算 SHA256，和 GitHub 提供的 digest 比较。已有版本会核对附件 ID、URL 和摘要，缺少摘要时重新下载核对。校验值可以识别文件变化，无法证明上游发布者的身份。
2. 为每个候选软件分别启动适用架构的只读任务，安装后核对版本、已配置的应用标识和安装凭据。先卸载，再从上一版测试升级并再次卸载。首次发布没有旧版本时只验证全新安装和卸载，两个示例项目另有历史版本测试数据。
3. 独立的 Ubuntu 发布任务检查同一次运行里的成功记录。仅全部目标架构通过的软件才会写入。失败项保留原 Cask，工作流显示失败，查看失败步骤定位原因。发布任务使用自带 GITHUB_TOKEN，需要 contents 写入权限。安装测试没有写入权限，不使用个人密钥。
4. 没有变化就不提交。分支在测试期间有新提交时普通推送会被拒绝，重新运行即可。不要强推。运行失败的通知可在 GitHub 个人 Settings → Notifications → Actions 调整。

[Tests](https://github.com/threadonium/homebrew-tap/actions/workflows/test.yml) 对代码变更和 PR 运行单元测试、语法检查和六种本地构造的安装包测试。开发用的测试应用仅在临时 Mac 上安装。工作流不启动第三方 GUI，不验证首次运行授权或应用内部功能。

## EgoLite

[配置](../apps/egolite.toml) 使用专用来源 `ego-cdn`。脚本从 [EgoLite README](https://github.com/citrolabs/ego-lite#readme) 中提取唯一的官方 ARM64 DMG 链接。下载服务器的 `x-amz-meta-omaha-version` 和 `x-amz-meta-sha256` 提供版本和摘要。只处理 Apple Silicon 包。可运行 `python3 scripts/manage.py update egolite --dry-run` 检查。

CDN 可能原址覆盖文件。即使链接不变，脚本也会检查版本。新版必须通过实际下载的 SHA256 校验、应用标识、版本、开发者签名、Gatekeeper 和 arm64 安装卸载测试。同版本换包、版本倒退或缺少摘要均停止发布。旧下载地址与新地址相同时无法取回历史安装包，跳过旧版升级测试。上游刚发布而 Tap 尚未更新时，Homebrew 可能报告校验不一致。请手动触发 Update tap 并填写 egolite，刷新 Tap 后重试，不要跳过校验。

若已有手动安装的 `ego lite.app`，请先保存工作并退出浏览器。内容完全一致时可用 `brew install --cask --adopt threadonium/tap/egolite` 尝试接管。不一致时请保留原安装，先备份再决定如何迁移。Cask 只安装应用，不启动浏览器或修改其配置。

## 隔离属性

本仓库生成的 Cask 在安装、重新安装和升级时运行 Homebrew 的 postflight_steps。请先把 Homebrew 更新到支持该接口的版本。普通的 `brew install --cask`、`brew upgrade` 与 `brew myapps` 都适用。单独运行 `brew update`、应用内升级和手动拖入的应用不会触发处理。

默认不清除。个人配置文件为 `~/.config/threadonium-tap/clear-quarantine`，每行一个准确的应用 Bundle ID，不支持通配符。文件必须归当前用户所有且不能是符号链接。可从对应的 `apps/*.toml` 中查找 `bundle_id`。若决定信任某个应用以及它的后续版本，可用文本编辑器将该 ID 加入文件。删除对应行可取消后续处理，移走该文件可全部关闭。关闭不会恢复已移除的属性。

安装包仍须通过 Homebrew SHA256 校验。安装后只处理本次安装的应用，核对 Info.plist 的标识后执行 `/usr/bin/xattr -drs com.apple.quarantine`。其中 `-s` 避免沿符号链接修改外部目标。不会请求额外管理员权限，遇到权限限制会保留失败项并打印错误。PKG 仅处理配置中列出的主应用。不会遍历整个 Applications 目录或清除其他扩展属性。

这会减少 macOS 对下载应用的首次启动检查。文件摘要无法证明发布者身份，尤其要留意未经签名或公证的软件。[Apple 的安全说明](https://support.apple.com/zh-cn/102445)
