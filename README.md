# AI MVP Lab

这是一个本地 MVP 工厂，用来快速验证游戏、App、Web 想法。

具体命令和完整使用流程看 [USAGE.md](USAGE.md)。

可视化工作台看 [MVPHUB.md](MVPHUB.md)。

```text
想法 -> 选模板 -> AI 生成界面/资产 -> 快速实现核心闭环 -> 发布链接/录视频 -> 收集反馈 -> 保留或放弃
```

## 目录

- `ideas/`：放想法卡片，不放 skill。
- `templates/`：放可复用的轻量模板。
- `templates.json`：配置模板显示名、说明和目录。
- `prototypes/`：每次验证生成一个独立 MVP。
- `assets/`：放 AI 生成的图片、音效、视频素材。
- `feedback/`：放曝光数据、评论、测试记录。
- `scripts/`：放创建原型等辅助脚本。

## 从想法创建 MVP

可视化方式：

```powershell
.\scripts\run-mvphub.ps1
```

命令行方式：

首次使用先注册命令：

```powershell
npm link
```

先复制一个想法卡片：

```powershell
copy ideas\001-dodge-core.md ideas\002-your-idea.md
```

改完卡片后创建原型：

```powershell
mvplab run idea 002-your-idea.md
```

## 从模板创建 MVP

```powershell
mvplab run list
mvplab run new game-2d-phaser your-project
```

如果只传项目名，会进入模板选择界面：

```powershell
mvplab run new your-project
```

## 运行单个 MVP

```powershell
cd prototypes\your-project
npm install
mvplab run dev
```

## 单个 MVP 的判断标准

- 用户是否一眼看懂。
- 5-15 秒视频是否有钩子。
- 操作反馈是否明确。
- 是否有人愿意继续玩或继续用。
- 是否有人收藏、评论、转发、预约。
