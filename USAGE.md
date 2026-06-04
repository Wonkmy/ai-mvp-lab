# AI MVP Lab 使用流程

这个项目的核心流程：

```text
想法 -> 选模板 -> 生成原型 -> 实现核心闭环 -> 运行/录视频 -> 收集反馈 -> 保留或放弃
```

## 可视化入口

启动 MVPHub：

```powershell
.\scripts\run-mvphub.ps1
```

作用：

- 用桌面界面管理 `ideas/`、`templates/`、`prototypes/`。
- 可以从 Idea 或模板直接创建原型。
- 可以新建、复制、编辑、移除模板配置。
- 可以打开原型目录、安装依赖、启动开发服务器。
- 可以创建和编辑反馈记录。
- 可以打开代码编辑器和本地页面。

详细说明看 [MVPHUB.md](MVPHUB.md)。

## 0. 首次注册 mvplab 命令

只需要在项目根目录执行一次：

```powershell
npm link
```

作用：

- 把当前项目注册成本机命令 `mvplab`。
- 注册后就可以使用 `mvplab run xxx`。

如果命令找不到，先确认当前是在项目根目录执行过 `npm link`。

## 1. 查看当前有哪些模板

```powershell
mvplab run list
```

作用：

- 查看 `templates/` 里可用的 MVP 模板。
- 选择后续要用哪个模板创建原型。

常见模板：

- `game-2d-phaser`：2D 游戏闭环。
- `game-visual-pixi`：视觉交互实验。
- `game-3d-three`：3D 空间实验。
- `web-tool-react`：Web 工具 MVP。
- `landing-page`：落地页验证。
- `mobile-capacitor`：移动端 MVP。
- `desktop-tauri`：桌面端 MVP。

## 2. 先写一个想法卡片

复制示例想法：

```powershell
copy ideas\001-dodge-core.md ideas\002-your-idea.md
```

作用：

- 在 `ideas/` 下创建一个新的想法卡片。
- 这个文件只写业务想法，不放 skill。

需要重点修改这些字段：

```md
## 项目名

your-idea

## 核心假设

这次 MVP 要验证什么？

## 核心钩子

用户第一眼为什么会停下来？

## 目标对象

给谁玩？给谁用？

## 验证问题

这次只验证一个最关键的问题。

## 选择模板

game-2d-phaser
```

说明：

- `项目名` 会成为 `prototypes/` 下的新目录名。
- `选择模板` 必须是 `mvplab run list` 里存在的模板 ID。

## 3. 从想法卡片创建 MVP

```powershell
mvplab run idea 002-your-idea.md
```

作用：

- 读取 `ideas/002-your-idea.md`。
- 根据 `## 选择模板` 复制对应模板。
- 在 `prototypes/your-idea/` 下生成一个新 MVP。
- 把想法里的核心信息写入新项目的 `mvp.json`。

生成后会得到类似目录：

```text
prototypes/
  your-idea/
    src/
    package.json
    README.md
    mvp.json
```

## 4. 直接从模板创建 MVP

如果不想先写想法卡片，也可以直接用模板创建：

```powershell
mvplab run new game-2d-phaser your-project
```

作用：

- 从 `game-2d-phaser` 模板创建 `prototypes/your-project/`。
- 适合临时快速试一个原型。

如果只传项目名：

```powershell
mvplab run new your-project
```

作用：

- 进入模板选择界面。
- 用上下键选择模板。
- 按 Enter 确认。

## 5. 运行单个 MVP

进入生成的原型目录：

```powershell
cd prototypes\your-idea
```

安装依赖：

```powershell
npm install
```

启动开发服务器：

```powershell
mvplab run dev
```

作用：

- 在本地启动这个 MVP。
- 终端会显示一个本地访问地址，例如 `http://localhost:5173/`。

## 6. 修改 MVP 内容

常见修改位置：

```text
prototypes\your-idea\src\main.ts
prototypes\your-idea\src\style.css
prototypes\your-idea\mvp.json
```

作用：

- `src/main.ts`：主要业务逻辑、游戏逻辑、页面逻辑。
- `src/style.css`：样式。
- `mvp.json`：记录这次 MVP 的假设、钩子、目标用户、状态。

## 7. 录视频或发布后记录反馈

反馈可以写到两个地方：

```text
ideas\002-your-idea.md
feedback\
```

建议先写回想法卡片的 `## 反馈记录`：

```md
## 反馈记录

- 发布时间：2026-06-04
- 平台：
- 播放/点击：
- 收藏/评论：
- 是否有人追问：
```

作用：

- 判断这个 MVP 是继续、修改，还是放弃。

## 8. 当前常用命令汇总

```powershell
mvplab run list
```

查看模板列表。

```powershell
copy ideas\001-dodge-core.md ideas\002-your-idea.md
```

复制一个新的想法卡片。

```powershell
mvplab run idea 002-your-idea.md
```

从想法卡片创建 MVP。

```powershell
mvplab run new game-2d-phaser your-project
```

直接从指定模板创建 MVP。

```powershell
mvplab run new your-project
```

进入交互界面选择模板并创建 MVP。

```powershell
cd prototypes\your-idea
```

进入某个 MVP 目录。

```powershell
npm install
```

安装这个 MVP 的依赖。

```powershell
mvplab run dev
```

启动这个 MVP。

## 9. 注意事项

- `ideas/` 只放想法卡片，不放 skill。
- 每个 MVP 只验证一个核心问题。
- 不要一开始就做完整产品，先做最小闭环。
- 原型目录已经存在时，脚本不会覆盖旧目录。
- 每次创建新 MVP 后，进入对应 `prototypes/xxx/` 目录再运行 `npm install` 和 `mvplab run dev`。
- `npm install` 是安装依赖，不属于项目运行命令，所以不用改成 `mvplab run install`。
