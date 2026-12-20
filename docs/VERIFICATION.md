# 验证记录

- 日期：2026-12-20
- 环境：Windows 11，Microsoft OpenJDK 21.0.12.1，NeoForge 21.1.172，Minecraft 1.21.1
- 模组版本：`karintea` 1.0.0

## 1. NeoForge GameTestServer

命令：

```powershell
.\gradlew.bat runGameTestServer --console=plain
```

结果：**BUILD SUCCESSFUL**，服务端日志确认：

```text
Enabled Gametest Namespaces: [karintea]
Loaded 1293 recipes
Loaded 1403 advancements
5 tests are now running
All 5 required tests passed :)
```

隐藏挑战在测试玩家先吃花梨、再喝花梨茶后弹出并完成：

```text
test-mock-player has completed the challenge [Huali Tea Party]
```

测试项：

| GameTest | 覆盖内容 |
| --- | --- |
| `itemsAreRegisteredWithIntendedProperties` | 两个物品的注册 ID、饥饿值与饱和度、稀有度、堆叠上限、饮用动画、玻璃瓶返还、狐狸食物标签与 `c:foods/fruit` 标签 |
| `fruitRecipeCraftsTwoAtAnyGridOffset` | 花梨 2×2 有序配方在 3×3 网格左上角与右下角两种摆放均产出 2 个 |
| `teaRecipeIsShapeless` | 花梨茶无序配方在两种不同材料位置/顺序下均产出 1 个 |
| `foodsCanBeEatenAndTeaReturnsABottle` | 花梨恢复 5 点饥饿值且只消耗 1 个；饱腹时仍可喝茶；喝完归还 1 个玻璃瓶并恢复饱和度 |
| `teaPartyAdvancementNeedsBothItems` | 只吃花梨不会完成隐藏挑战；同一位玩家再喝花梨茶后挑战完成 |

## 2. 静态资源与发布包校验

命令：

```powershell
python tools\validate_resources.py --jar build\libs\karintea-1.21.1-1.0.0.jar
```

结果：

```text
OK: 142 resource and packaging checks passed
Checked jar: build\libs\karintea-1.21.1-1.0.0.jar
```

检查覆盖：

- `neoforge.mods.toml` 占位符已展开，模组 ID、版本、Logo、依赖和彩蛋署名完整。
- 中英文语言键集合一致，物品名称、提示与进度翻译均存在；Java 引用的翻译键都能在语言文件中找到。
- 两张 16×16 物品贴图与 256×256 模组图标为有效 PNG；物品模型引用正确贴图。
- 花梨与花梨茶的配方类型、材料、图案、产出数量与解锁进度结构正确。
- 隐藏挑战的父进度、图标、隐藏标志、两个消耗条件、奖励与翻译键正确。
- 发布 JAR 包含全部运行所需资源，不包含 GameTest 类或测试结构；内嵌 JSON 全部可解析。
- 许可证为 MITNC-1.0 官方全文，版权行与 SPDX 标识 `LicenseRef-MITNC-1.0` 正确；`gradle.properties`、发布 JAR 元数据与 README 说明一致。
- `.github/` 下的 CI、标签发布工作流、Issue 表单与 PR 模板，以及贡献指南、变更日志和 GitHub 发布说明文件齐全；工作流 YAML 已通过解析检查。

## 3. 干净构建

命令：

```powershell
.\gradlew.bat clean build --console=plain
```

结果：**BUILD SUCCESSFUL**。发布文件为 `dist/karintea-1.21.1-1.0.0.jar`。

## 4. 客户端启动冒烟检查

命令：

```powershell
.\gradlew.bat runClient --console=plain
```

结果：开发客户端成功启动，日志确认：

```text
Mod List:
    Karin Tea 1.0.0 (karintea)
    Minecraft 1.21.1 (minecraft)
    NeoForge 21.1.172 (neoforge)

Reloading ResourceManager: vanilla, mod_resources, mod/karintea, mod/neoforge
Sound engine started
```

启动日志中没有 `ERROR`、异常或模组资源加载失败；确认主菜单已出现后正常终止了开发客户端进程。该检查用于发现客户端入口、资源包和事件注册的启动期问题。

## 未覆盖范围

本次验证没有在图形客户端中进入世界进行人工试玩，因此不包含对物品在物品栏中的实际观感、提示文字换行宽度或字体渲染效果的人工确认。贴图、模型、语言文件和客户端事件类均已通过编译或静态校验，客户端启动与资源重载已通过冒烟检查；服务端运行与游戏逻辑通过 GameTest 验证。
