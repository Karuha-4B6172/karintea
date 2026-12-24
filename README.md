# 花梨茶话 · Karin Tea

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

![花梨茶话：一壶清甜，两份彩蛋。](docs/banner.png)

## 版本信息

| 项目 | 内容 |
| --- | --- |
| 模组名称 | 花梨茶话 / Karin Tea |
| 模组 ID | `karintea` |
| 版本 | 1.0.0 |
| Minecraft | 1.21.1 |
| NeoForge | ≥ 21.1.172 |
| 运行环境 | 客户端与服务端均需安装（多人游戏时） |
| 许可证 | [MITNC-1.0](LICENSE)（SPDX：`LicenseRef-MITNC-1.0`） |

## 安装

你都玩mod了还不会做这个？

## 新增内容

| 物品 | 类型 | 恢复效果 | 特性 |
| --- | --- | --- | --- |
| **花梨** | 食物 | 5 点饥饿值、6 点饱和度 | 64 个堆叠；稀有度「罕见」；可作为狐狸食物，并加入 `c:foods/fruit` 标签 |
| **花梨茶** | 饮品 | 3 点饥饿值、3 点饱和度 | 16 个堆叠；饱腹时也能饮用；有饮用动画与轻柔的啜饮声；饮用后归还一个玻璃瓶 |

## 合成配方

![花梨与花梨茶的合成配方](docs/recipes.png)

## 从源码构建

需要 JDK 21。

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

### 重新生成美术

```bash
python tools/generate_assets.py
python tools/generate_test_structure.py
```

## 许可证

本项目采用 **[MIT + NO CLAUDE License（MITNC-1.0）](https://github.com/the-shop/mitnc)**。然并卵这只是个象征，起不到什么实际意义。
