# 参与贡献

感谢你愿意改进「花梨茶话 / Karin Tea」！

## 开始之前

- 小修复、文档改进和测试补充可以直接提交 Pull Request。
- 较大的玩法改动、新增依赖或重构，建议先开 Issue 讨论范围，避免重复劳动。
- 请只提交你本人创作或拥有明确再许可权利的内容；不要直接加入他人的头像、贴图、音乐、代码或模型。
- 讨论请保持友善，尊重不同经验水平的贡献者。

## 本地开发

需要 **JDK 21**。运行资源校验和发布打包脚本还需要 Python 3.11 或更新版本；重新生成美术需要额外安装 Pillow。

```bash
# Linux / macOS
./gradlew clean build
./gradlew runGameTestServer
python3 tools/validate_resources.py --jar build/libs/karintea-1.21.1-1.0.0.jar
```

```powershell
# Windows PowerShell
$env:JAVA_HOME = "C:\path\to\jdk-21"
.\gradlew.bat clean build
.\gradlew.bat runGameTestServer
python tools\validate_resources.py --jar build\libs\karintea-1.21.1-1.0.0.jar
```

`runGameTestServer` 会自动启动测试服务器、运行全部 GameTest 并退出。新增游戏逻辑时，请尽量在 [KarinTeaGameTests.java](src/main/java/com/karintea/gametest/KarinTeaGameTests.java) 中补充对应测试。

## 代码与资源约定

- 使用 Java 21；遵循现有包结构与命名风格。
- 同时维护 `zh_cn.json` 与 `en_us.json`，两种语言的键集合应保持一致。
- 物品 ID、注册名和配方路径一经发布应保持稳定，避免破坏已有存档。
- 修改数据资源后运行 `tools/validate_resources.py`，确保配方、进度、模型和语言键仍然完整。
- 改动 Java 代码后重新运行 `runGameTestServer`；改动发布元数据或打包逻辑后重新运行 `tools/package_release.py`。
- 美术资源应为本项目原创或具有清晰许可；生成脚本位于 `tools/generate_assets.py`。

## Pull Request 清单

- [ ] 改动范围清晰，并说明了动机与行为变化。
- [ ] 已在本地通过 `clean build` 与 `runGameTestServer`。
- [ ] 已通过 `tools/validate_resources.py`。
- [ ] 新增或修改的文本同时提供中文与英文。
- [ ] 没有提交 `build/`、`run/`、`.gradle/`、日志或 IDE 私有文件。
- [ ] 没有包含无权再许可的第三方素材。

## 贡献许可

提交 Pull Request、补丁或其他贡献，即表示你同意该贡献按本仓库的 **MIT + NO CLAUDE License（MITNC-1.0，SPDX：`LicenseRef-MITNC-1.0`）** 授权，并确认你有权作出该授权。该许可要求衍生作品继续受其第 2 节（NO CLAUDE EXCLUSION）约束，且不得向被排除方转授权。

本项目不使用 CLA；贡献者保留其贡献的著作权。
