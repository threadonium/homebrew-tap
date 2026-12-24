# 软件配置参考

每个软件对应一个 `apps/<token>.toml`。以下示例使用虚构项目，实际可运行的配置见 [Filee](../apps/filee.toml) 和 [Sapphire](../apps/sapphire.toml)。

```toml
name = "Example Reader"
token = "example-reader"
repo = "owner/ExampleReader"
desc = "Document viewer"
min_macos = "14.0"
bundle_id = "org.example.reader"

[release]
channel = "stable"
strip_prefix = "v"

[assets]
universal = "ExampleReader-{version}.zip"

[install]
type = "app"
target = "Viewer/Example Reader.app"
```

| 字段 | 规则 |
|---|---|
| name / desc | 显示名和一句简短介绍 |
| token | 与配置文件名一致，小写字母、数字和短横线，首字符不能为短横线 |
| repo | GitHub 的 owner/repository，使用大小写一致的正式路径 |
| min_macos | macOS 主版本，如 13、14、15、26，使用字符串，允许以 .0 结尾。有明确小版本要求时可填 14.2 等，安装前会检查 |
| bundle_id | 可选。设置后在测试安装时核对应用标识，并支持本机按应用配置隔离属性 |
| caveats | 可选。安装时显示的说明，放在第一个表头之前 |
| release | 使用 latest 稳定版。标签 v1.2.3 填前缀 v，纯数字版本填空字符串。去掉前缀后只接受数字和点 |
| assets | 填 universal、单个架构，或同时填 arm64 和 x86_64。每项必须唯一匹配 |
| install.type | app 或 pkg，按实际安装目标选择 |
| install.target | 包内相对路径，包括扩展名。直接下载的 PKG 填原始文件名，允许使用 `{version}` 或 `{tag}` |
| install.app | PKG 安装到 /Applications 的应用名，可选。设置后检查安装、CPU 架构及卸载结果 |
| uninstall.pkgutil | PKG 必填。由一项或多项完整安装凭据组成的数组，与 APP 的 bundle_id 分开核实 |

### 附件匹配

`{tag}` 表示完整标签，`{version}` 表示去掉前缀后的版本。文件名默认逐字匹配。以 `regex:` 开头时使用 Python 正则表达式匹配整个文件名，变量值自动转义。使用 TOML 单引号保留正则反斜杠。

```toml
[assets]
arm64 = 'regex:Reader-{version}-(arm64|aarch64)\.dmg'
x86_64 = 'regex:Reader-{version}-(x64|x86_64)\.dmg'
```

### DMG、ZIP 或 TAR.GZ 中的 PKG

替换上例中的 assets 和 install，并增加卸载规则。直接下载 PKG 时可参照 Sapphire。

```toml
[assets]
universal = "Reader-{tag}.tar.gz"

[install]
type = "pkg"
target = "Installer/Reader.pkg"
app = "Reader.app"

[uninstall]
pkgutil = ["org.example.reader.installer"]
```

同一软件的不同架构共用一个安装目标路径。若两个独立 PKG 的文件名不同、不同架构需要不同安装步骤，或版本包含特殊后缀，请使用手写 Cask。
