# 花梨茶话 · Karin Tea

![花梨茶话：种一棵花梨，泡一壶暖茶。](docs/banner.png)

## 版本信息

| 项目 | 内容 |
| --- | --- |
| 模组名称 | 花梨茶话 / Karin Tea |
| 模组 ID | `karintea` |
| 版本 | 1.1.0 |
| Minecraft | 1.21.1 |
| NeoForge | ≥ 21.1.172 |
| 运行环境 | 客户端与服务端均需安装（多人游戏时） |

## 安装

你都玩mod了还不会做这个？

## 新增内容

| 物品 / 方块 | 类型 | 效果与用途 | 特性 |
| --- | --- | --- | --- |
| **花梨** | 食物 | 恢复 5 点饥饿值、6 点饱和度 | 64 个堆叠；可作为狐狸食物；可堆肥 |
| **花梨茶** | 饮品 | 恢复 3 点饥饿值、3 点饱和度；获得生命恢复 I（6 秒）与速度 I（30 秒） | 16 个堆叠；饱腹时可饮用；归还玻璃瓶 |
| **花梨酥** | 食物 | 恢复 6 点饥饿值、8.4 点饱和度 | 0.8 秒快速食用；64 个堆叠；可堆肥 |
| **花梨核** | 种子 | 种在耕地上长成花梨丛 | 由 1 个花梨合成；可堆肥 |
| **花梨丛** | 作物方块 | 成熟后右键采收 2–3 个花梨 | 4 个生长阶段；骨粉可加速；采收后回到阶段 1 继续生长 |

### 玩法提示

- 花梨丛只种在耕地上，不需要水也能生长，但光照至少为 9。
- 采收成熟花梨丛不会破坏植株；破坏花梨丛会返还一颗花梨核。
- 花梨茶现在是一件实用的暖饮：生命恢复与速度效果在饱腹时饮用也会生效。
- 进度页「花梨茶话」会记录你的第一次品尝、第一杯茶、第一炉花梨酥和最终茶话会挑战。

## 合成配方

![花梨、花梨茶、花梨核与花梨酥的合成配方](docs/recipes.png)

- **花梨 ×2**：糖 + 苹果 + 甜浆果 + 粉红色花簇，按 2×2 摆放。
- **花梨茶 ×1**：花梨 + 玻璃瓶 + 糖，无序合成。
- **花梨核 ×1**：花梨，无序合成。
- **花梨酥 ×2**：花梨 + 糖 + 小麦，无序合成。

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
