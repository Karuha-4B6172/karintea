# 发布到 GitHub

本文档记录把本仓库首次推送到 GitHub、启用自动验证和发布版本时的建议步骤。仓库中的 GitHub 配套文件已经准备好。

## 1. 发布前确认

1. **版权行**：`LICENSE` 当前使用项目名义 `Copyright (c) 2026 Karin Tea Project`。如果你希望许可证上署真实姓名或常用网名，请在首次公开发布前修改这一行；`mod_authors` 也可同步调整。
2. **版本号**：当前为 `1.0.0`。升级版本时至少同步检查以下位置：
   - `gradle.properties` 中的 `mod_version`
   - `README.md` 中的 JAR / 源码归档链接
   - `tools/validate_resources.py` 与 `tools/package_release.py` 中的默认文件名
   - `.github/workflows/ci.yml` 与 `release.yml` 中的 JAR 路径
   - `CHANGELOG.md`
3. **许可证类型**：本项目使用 MITNC-1.0。不要把它改成 MIT，也不要在 GitHub 创建仓库时再选择其他许可证模板；仓库根目录的 `LICENSE` 已经包含官方全文。
4. **本地验证**：

   ```bash
   ./gradlew clean build runGameTestServer --console=plain
   python3 tools/validate_resources.py --jar build/libs/karintea-1.21.1-1.0.0.jar
   python3 tools/package_release.py
   ```

## 2. 创建 GitHub 仓库

推荐设置：

| 设置 | 建议值 |
| --- | --- |
| Repository name | `karintea` |
| Description | `A tiny source-available Minecraft 1.21.1 NeoForge easter-egg mod: Huali pear and Huali tea.` |
| Visibility | Public |
| Add a README | 不勾选，仓库中已有 |
| Add .gitignore | 不勾选，仓库中已有 |
| Choose a license | 不勾选，仓库中已有 MITNC-1.0 全文 |
| Topics | `minecraft`, `minecraft-mod`, `neoforge`, `neoforge-mod`, `karintea`, `source-available` |

如果本地仓库尚未添加远端，执行：

```bash
git remote add origin https://github.com/<你的用户名>/karintea.git
git push -u origin main
```

推送后，在 GitHub 仓库页面 **About** 中补充描述与 Topics。GitHub 的许可证识别可能显示为 `Other`，这是 MITNC-1.0 作为自定义许可的正常结果；README 中的 MITNC 徽章和 SPDX 标识已经说明实际许可。

创建仓库后，可以把下面的 CI 徽章加到 README 顶部：

```markdown
[![Build and verify](https://github.com/<你的用户名>/karintea/actions/workflows/ci.yml/badge.svg)](https://github.com/<你的用户名>/karintea/actions/workflows/ci.yml)
```

## 3. 自动验证（CI）

[`.github/workflows/ci.yml`](../.github/workflows/ci.yml) 会在以下时机运行：

- 推送到 `main`
- 提交 Pull Request
- 在 Actions 页面手动触发

CI 使用 Ubuntu、Temurin JDK 21 与 Python 3.12，依次执行构建、GameTestServer、资源与 JAR 校验、发布包打包，并上传 `dist/` 作为工作流产物。

建议在仓库 **Settings → Branches** 中为 `main` 添加分支保护，要求 `Build, GameTest, validate` 检查通过后再合并。

## 4. 发布版本

[`.github/workflows/release.yml`](../.github/workflows/release.yml) 会在推送 `v*` 标签时运行。工作流会先核对标签与 `gradle.properties` 中的 `mod_version` 是否一致，然后重新构建、运行全部测试，并创建 GitHub Release。

发布 `1.0.0`：

```bash
git tag -a v1.0.0 -m "Karin Tea 1.0.0"
git push origin v1.0.0
```

Release 附件包括：

- `karintea-1.21.1-1.0.0.jar`
- `karintea-1.21.1-1.0.0-source.zip`
- `SHA256SUMS.txt`

如果发布步骤因权限失败，请到 **Settings → Actions → General → Workflow permissions** 检查是否允许工作流写入仓库内容（Release 工作流声明了 `contents: write`）。仓库所有者可以在 Actions 页面手动重新运行失败的任务。

## 5. 仓库设置建议

- 启用 **Issues**，仓库已提供 Bug 反馈与功能建议表单。
- 启用 **Discussions**（可选），用于玩法交流与展示。
- 在 **Settings → Security** 中启用 Dependabot alerts 与 secret scanning（公开仓库可用时）。
- 不要提交 `.gradle/`、`build/`、`run/`、日志、IDE 配置或个人访问令牌。
- 发布前再次确认 `git status` 干净，并且 `LICENSE`、`README.md`、`gradle.properties` 与构建出的 JAR 元数据一致。
