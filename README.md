# threadonium / tap

[![更新](https://github.com/threadonium/homebrew-tap/actions/workflows/update.yml/badge.svg)](https://github.com/threadonium/homebrew-tap/actions/workflows/update.yml)
[![测试](https://github.com/threadonium/homebrew-tap/actions/workflows/test.yml/badge.svg)](https://github.com/threadonium/homebrew-tap/actions/workflows/test.yml)

在 Apple Silicon 和 Intel Mac 上用 Homebrew 管理桌面软件。安装包直接来自上游，Tap 保存固定版本、下载地址、SHA256 和安装规则。此仓库由个人维护，与上游项目及 Homebrew 官方无隶属关系。

## 快速开始

已手动安装过这些应用的用户请先看[迁移说明](docs/TROUBLESHOOTING.md)。首次使用需要新版 [Homebrew](https://brew.sh/)。第三方 Tap 的代码以你的用户权限运行，请先审阅代码。

```sh
brew tap threadonium/tap
brew trust threadonium/tap
brew myapps list
```

按需选择命令。整套安装会包含以后加入本仓库的应用，并跳过不支持当前芯片的单架构包。日常更新仅处理已安装且未固定版本的本仓库软件。

| 操作 | 命令 |
|---|---|
| 安装单个 | `brew install --cask threadonium/tap/filee` |
| 选择多个 | `brew install --cask sapphire filee` |
| 安装整套 | `brew myapps install --all` |
| 检查更新 | `brew myapps outdated` |
| 更新已安装项 | `brew myapps upgrade` |
| 升级单个 | `brew upgrade --cask threadonium/tap/sapphire` |
| 卸载单个 | `brew uninstall --cask threadonium/tap/filee` |

也可以跳过整仓信任，直接用下面列表中的全名安装单项。扩展命令可单独授权 `brew trust --command threadonium/tap/myapps`。若存在同名软件请使用全名。[Homebrew 信任说明](https://docs.brew.sh/Tap-Trust)

## 自动维护的软件

<!-- apps -->
| 软件 | 版本 | 格式 | 架构 | 安装 |
|---|---|---|---|---|
| [EgoLite](https://github.com/citrolabs/ego-lite) | 0.6.6.28 | DMG | arm64 | `brew install --cask threadonium/tap/egolite` |
| [Filee](https://github.com/KnifeLemon/Filee) | 2.8.0 | DMG | arm64 / x86_64 | `brew install --cask threadonium/tap/filee` |
| [folia-major](https://github.com/chthollyphile/folia-major) | 0.8.4 | DMG | arm64 | `brew install --cask threadonium/tap/folia` |
| [MirageWallpaper](https://github.com/laobamac/MirageWallpaper) | 1.1.7 | ZIP | arm64 | `brew install --cask threadonium/tap/mirage` |
| [Sapphire](https://github.com/cshariq/Sapphire) | 3.7 | PKG | 通用 | `brew install --cask threadonium/tap/sapphire` |
<!-- /apps -->

- EgoLite 仅收录 Apple Silicon 版，需要 macOS 13 或更高版本。安装包来自项目 README 中的官方 CDN，[更新方式与迁移注意事项](docs/AUTOMATION.md#egolite)。
- [Folia](https://github.com/chthollyphile/folia-major/releases/latest) 使用 Apple Silicon DMG，最低 macOS 12。上游说明当前构建尚未公证。
- [Mirage](https://github.com/laobamac/MirageWallpaper/releases/latest) 使用 Apple Silicon ZIP，最低 macOS 14.2。只安装主应用，编辑器等可选组件由应用自行管理。
- Sapphire 需要 macOS 14 或更新系统。PKG 通过系统安装器安装，可能要求管理员密码。
- Filee 需要 macOS 13 或更新系统。DMG 只提供图形界面。当前版本尚未经过 Apple 公证，请阅读[首次启动说明](docs/TROUBLESHOOTING.md)。
- 上述为应用的最低版本，Homebrew 自身的系统要求也适用。

## 安装后的隔离属性

默认保留 macOS 的隔离属性。若本机已在 [个人清单](docs/AUTOMATION.md#隔离属性) 中列出应用，安装或升级完成后会自动移除该应用包内的 `com.apple.quarantine`。这会减少 macOS 首次打开下载应用时的检查，请只对信任的软件启用。

## 维护

北京时间每天 08:17 检查最新稳定版。新版本在适用架构的临时 Mac 上通过安装测试后，机器人更新本仓库。你的 Mac 只在你运行更新命令时升级。若设置了 `HOMEBREW_NO_AUTO_UPDATE`，请先手动运行 `brew update`。

[添加软件](docs/ADD_APP.md) · [配置参考](docs/CONFIGURATION.md) · [定时与手动更新](docs/AUTOMATION.md) · [迁移和排错](docs/TROUBLESHOOTING.md)

仓库脚本和文档采用 [MIT 许可](LICENSE)。应用及其安装包由各上游项目按各自许可提供。
