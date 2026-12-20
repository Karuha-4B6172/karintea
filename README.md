# 花梨茶话 · Karin Tea

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

![花梨茶话：一壶清甜，两份彩蛋。](docs/banner.png)

一个给 **Minecraft 1.21.1 NeoForge** 的轻量彩蛋模组：把带着花香的「花梨」和一杯会归还玻璃瓶的「花梨茶」加进游戏，再藏一场只有尝过两者才会出现的茶话会。

[下载模组 JAR](dist/karintea-1.21.1-1.0.0.jar) · [下载源码归档](dist/karintea-1.21.1-1.0.0-source.zip) · [合成配方](#合成配方) · [验证记录](docs/VERIFICATION.md)

## 版本信息

| 项目 | 内容 |
| --- | --- |
| 模组名称 | 花梨茶话 / Karin Tea |
| 模组 ID | `karintea` |
| 版本 | 1.0.0 |
| Minecraft | 1.21.1 |
| NeoForge | 已测试 21.1.172；依赖声明为 `[21.1.172,)` |
| Java | 21 |
| 运行环境 | 客户端与服务端均需安装（多人游戏时） |
| 许可证 | [MITNC-1.0](LICENSE)（SPDX：`LicenseRef-MITNC-1.0`） |

## 安装

1. 为 Minecraft **1.21.1** 安装 **NeoForge 21.1.172 或更新的 21.1.x 版本**。
2. 将 [karintea-1.21.1-1.0.0.jar](dist/karintea-1.21.1-1.0.0.jar) 放入对应游戏实例的 `mods` 文件夹。
3. 启动游戏。物品会出现在创造模式物品栏的「食物与饮品」页；生存模式可在获得材料后按配方合成。
4. 多人游戏时，服务端与所有加入的客户端都应安装本模组，否则会出现注册表不同步。

> 首次启动需要下载 NeoForge 与 Minecraft 的依赖，之后可离线运行。

## 新增内容

| 物品 | 类型 | 恢复效果 | 特性 |
| --- | --- | --- | --- |
| **花梨** | 食物 | 5 点饥饿值、6 点饱和度 | 64 个堆叠；稀有度「罕见」；可作为狐狸食物，并加入 `c:foods/fruit` 标签 |
| **花梨茶** | 饮品 | 3 点饥饿值、3 点饱和度 | 16 个堆叠；饱腹时也能饮用；有饮用动画与轻柔的啜饮声；饮用后归还一个玻璃瓶 |

两种物品均为**彩蛋性质**，不会破坏原版平衡：花梨略优于苹果，花梨茶则是一份能反复装瓶的暖饮。

### 彩蛋细节

- **物品提示**：花梨的提示里藏着「清甜里，藏着一小片花香」与哔哩哔哩线索；花梨茶则写着「慢慢喝，别烫着」与 QQ 线索。
- **隐藏挑战「花梨茶话会」**：在同一段冒险中既吃过花梨、又喝过花梨茶，才会解锁。它不会提前出现在进度树里，完成后才会弹出挑战提示并奖励 20 点经验。
- **原创视觉**：花梨长着两片蓝色猫耳叶和一朵小花；花梨茶系着蓝丝带，茶面上趴着一只白猫形状的奶泡。这是对参考账号气质的原创演绎，不直接使用其头像或任何第三方图片素材。
- **配方书解锁**：拿到粉红色花簇时会解锁花梨配方；拿到玻璃瓶时会解锁花梨茶配方。配方本身也始终可以直接摆放合成。

### 彩蛋线索与署名

彩蛋线索来自用户提供的参考：

- 哔哩哔哩空间：[Karuha是只花梨梨（UID 21994033）](https://space.bilibili.com/21994033)
- QQ：`371437113`

本模组是**非官方同人彩蛋作品**，不代表所引用账号持有人制作、赞助或背书；相关名称、账号与角色归其各自权利人所有。模组代码与原创美术采用 [MITNC-1.0](LICENSE) 许可证。

## 合成配方

![花梨与花梨茶的合成配方](docs/recipes.png)

### 花梨 ×2（有序合成）

在 3×3 合成格中摆出一个 2×2 图案；它可以放在合成格的任意 2×2 区域。

|  |  |  |
| --- | --- | --- |
| 糖 | 苹果 |  |
| 甜浆果 | 粉红色花簇 |  |
|  |  |  |

结果：**花梨 ×2**。

### 花梨茶 ×1（无序合成）

把以下三样材料放进合成格的任意三个格子：

- 花梨 ×1
- 玻璃瓶 ×1
- 糖 ×1

结果：**花梨茶 ×1**。喝完后玻璃瓶会回到背包（创造模式或背包已满时按原版规则处理）。

## 从源码构建

需要 JDK 21。项目自带 Gradle Wrapper，不需要单独安装 Gradle。

### Windows PowerShell

```powershell
$env:JAVA_HOME = "C:\path\to\jdk-21"
.\gradlew.bat clean build
.\gradlew.bat runGameTestServer
python tools\validate_resources.py
python tools\package_release.py
```

### Linux / macOS

```bash
JAVA_HOME=/path/to/jdk-21 ./gradlew clean build
./gradlew runGameTestServer
python3 tools/validate_resources.py
python3 tools/package_release.py
```

构建产物位于 `build/libs/karintea-1.21.1-1.0.0.jar`。`runGameTestServer` 会启动一个临时的 NeoForge 测试服务器，运行 5 项 GameTest 后自动退出。静态检查脚本同时校验语言键、模型、贴图、配方、进度、标签、MITNC 许可元数据、GitHub 配套文件和最终 JAR 的内容。

### 重新生成美术

`docs/banner.png`、`docs/recipes.png`、模组图标与两张物品贴图都由 [tools/generate_assets.py](tools/generate_assets.py) 生成，需要 Python 3 与 Pillow。配方示意图会优先读取本地构建出的原版资源 JAR 中的材料图标；没有该 JAR 时会退回文字标签。

```bash
python tools/generate_assets.py
python tools/generate_test_structure.py
```

## 项目结构

```text
src/main/java/com/karintea/          模组入口、物品注册、花梨茶物品、提示事件、GameTest
src/main/resources/assets/karintea/  中英文语言文件、物品模型与 16×16 像素贴图
src/main/resources/data/             配方、配方解锁进度、隐藏挑战、物品标签
tools/                               美术生成、测试结构生成、静态校验脚本
docs/                                预览图、配方图与验证记录
dist/                                可直接安装的 JAR 与源码归档
.github/                             CI、标签发布工作流、Issue 表单与 PR 模板
```

## GitHub 发布与贡献

仓库已包含 GitHub Actions 持续集成、`v*` 标签发布工作流、Issue 表单、PR 模板与贡献指南：

- 推送到 `main` 或提交 PR 时，CI 会使用 JDK 21 执行构建、5 项 GameTest、资源校验与发布包检查。
- 推送形如 `v1.0.0` 的标签时，Release 工作流会再次验证并创建 GitHub Release，上传 JAR、源码归档和 `SHA256SUMS.txt`。
- 欢迎提交 Issue 和 PR。提交贡献即表示同意按 MITNC-1.0 授权；请只提交你有权贡献的内容。

首次推送到 GitHub 的步骤、推荐仓库描述和标签发布说明见 [docs/PUBLISHING.md](docs/PUBLISHING.md)，参与开发前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 验证记录

本次发布前已通过：

- **5 / 5 项 NeoForge GameTest**：物品注册与属性、花梨有序配方（含平移摆放）、花梨茶无序配方、食用与玻璃瓶返还、隐藏挑战需两种物品。
- **142 项静态与打包检查**：JSON、语言键、模型与贴图、配方与进度结构、MITNC 许可与版权元数据、GitHub 配套文件、JAR 元数据、开发文件排除等。
- **客户端启动冒烟检查**：`runClient` 成功加载 `mod/karintea` 资源并进入主菜单，启动日志无错误或异常。
- **clean build 成功**，使用 JDK 21.0.12.1、NeoForge 21.1.172。

完整记录见 [docs/VERIFICATION.md](docs/VERIFICATION.md)。自动验证覆盖服务端运行、数据加载、合成逻辑、发布包内容与客户端启动；没有在图形客户端中进入世界进行人工试玩。

## 许可证

本项目采用 **[MIT + NO CLAUDE License（MITNC-1.0）](https://github.com/the-shop/mitnc)**，完整条款见 [LICENSE](LICENSE)，SPDX 标识为 `LicenseRef-MITNC-1.0`。

MITNC-1.0 在 MIT 风格的许可基础上，明确排除 Anthropic, PBC 及其关联方、代表其行事的个人，以及由其拥有或控制的爬虫、训练、评估与自动化系统；任何向被排除方转授权或提供作品的尝试均无效。除这些排除对象外，任何人都可以免费使用、复制、修改、合并、发布、分发、再许可和销售本作品，但必须保留版权与许可声明，并使衍生作品继续受 MITNC-1.0 第 2 节约束。

> **许可性质说明**：MITNC-1.0 是 **source-available** 自定义许可，不是 OSI 认证的开源许可，也不是 FSF 自由软件许可。GitHub 可能会把本仓库识别为 `Other`，而不是某个标准 SPDX 许可证。本项目采用该许可，因此在严格术语下应描述为「公开源代码」而非「OSI 开源」。

许可证版权行为 `Copyright (c) 2026 Karin Tea Project`；如需改为个人真实姓名或常用网名，请在首次公开发布前修改 [LICENSE](LICENSE) 中的版权行。Minecraft 是 Mojang Studios / Microsoft 的商标；NeoForge 归其各自贡献者所有。本模组与 Mojang、Microsoft、The Shop 或所引用账号持有人均无隶属关系。
