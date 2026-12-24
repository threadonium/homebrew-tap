# 添加一个 GitHub 项目

## 直接在网页操作

1. 打开上游的 Releases，确认最新稳定版提供可直接下载的 macOS 包。查看支持架构、最低系统、签名状况和实际安装目标。只添加你信任的软件，PKG 可能以管理员权限执行脚本。
2. 在本仓库 [apps 目录](../apps) 选择 Add file → Create new file，文件名使用小写英文、数字和短横线，例如 `example-reader.toml`。复制 [Filee](../apps/filee.toml) 或 [Sapphire](../apps/sapphire.toml) 配置。
3. 按[字段说明](CONFIGURATION.md)替换示例值，删除不适用的可选字段。不要保留示例中的应用 ID、安装凭据或特殊提示。
4. 提交到 main，或先发 PR，合并后在 [Update tap](https://github.com/threadonium/homebrew-tap/actions/workflows/update.yml) 看结果。成功后机器人提交 Cask、版本记录和 README 表格。失败时只修正配置即可重试。
5. 本机运行 `brew update`，再用 `brew install --cask threadonium/tap/example-reader` 安装。请替换示例名。

## 本地检查

维护脚本需要 Python 3.11+、curl 和 Git。脚本没有第三方 Python 依赖。普通安装用户只需 Homebrew。

```sh
git clone https://github.com/threadonium/homebrew-tap.git
cd homebrew-tap
python3 scripts/manage.py inspect KnifeLemon/Filee
python3 scripts/manage.py validate
python3 scripts/manage.py update filee --dry-run
python3 scripts/manage.py update --all --dry-run --verify
python3 -m unittest discover -s tests -v
```

`inspect` 列出最新稳定版标签及所有附件。预览会下载需要验证的文件，但不写入版本记录。去掉 `--dry-run` 可在本地生成变更供检查。日常维护只提交 TOML，让 Actions 从上一次通过测试的版本开始验证。直接推送生成文件会跳过发布前的安装验证。不要在自己的 Mac 上运行云端安装测试。

## 怎样找安装目标

- **DMG** 用 Finder 打开磁盘映像，查看实际的 APP 或 PKG 文件名，保留大小写、空格和子路径。忽略指向 Applications 的快捷方式。检查后推出磁盘。ZIP 用 `unzip -Z1 Example.zip`，TAR.GZ 用 `tar -tzf Example.tar.gz` 查看目录。
- **APP** 使用下面的只读命令检查实际文件。若未声明最低版本，查看上游文档。通用包要能同时运行在 arm64 和 x86_64 上。
- **PKG** 先执行 `pkgutil --check-signature Example.pkg` 和 `pkgutil --payload-files Example.pkg`。用下方命令展开并查看 PackageInfo 的 identifier。多组件包逐项核实，避免包含其他软件共用的凭据。不要猜测凭据或填通配符。

```sh
app="/Applications/Filee.app"
plist="$app/Contents/Info.plist"
plutil -extract CFBundleIdentifier raw "$plist"
plutil -extract LSMinimumSystemVersion raw "$plist"
exe=$(plutil -extract CFBundleExecutable raw "$plist")
lipo -archs "$app/Contents/MacOS/$exe"

work=$(mktemp -d)
pkgutil --expand Example.pkg "$work/expanded"
find "$work/expanded" -name PackageInfo -exec grep -o 'identifier="[^"]*"' {} \;
```

## 特殊项目

一个安装包包含多个必装应用、需要交互式安装器、系统扩展、守护进程或复杂卸载时，请先参考 [Cask Cookbook](https://docs.brew.sh/Cask-Cookbook)，在 `Casks/<token>.rb` 手写定义。不要为同名项目建立 TOML，禁止与自动生成文件重名。手写项需要手动验证和更新版本、SHA256，仍可通过 `brew myapps list` 和批量命令管理。README 自动表格仅包含自动维护的软件。
