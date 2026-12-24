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
