# Ideas

这里放“想法卡片”，不是放 skill。

每个想法一个 Markdown 文件，用来在开发前先判断值不值得做。

## 最简单流程

```powershell
copy ideas\001-dodge-core.md ideas\002-your-idea.md
mvplab run idea 002-your-idea.md
cd prototypes\your-idea
npm install
mvplab run dev
```

## 想法卡片关键字段

- `## 项目名`：生成到 `prototypes/` 下的目录名。
- `## 选择模板`：例如 `game-2d-phaser`。
- `## 核心假设` / `## 验证问题`：写入生成项目的 `mvp.json`。
- `## 核心钩子`：记录这个 MVP 第一眼吸引人的点。
- `## 反馈记录`：发布或录视频后，把数据和评论补回来。

## skill 放哪里

`ideas/` 只存业务想法。

如果以后要做“自动生成想法卡片”这类能力，更适合放在 `scripts/` 或单独的 `skills/` 目录。
