# MVPHub 可视化工作台

MVPHub 是 `ai-mvp-lab` 的本地可视化管理入口。

它不是可视化编辑器，不负责写具体原型代码。它负责把当前命令行流程做成桌面界面：

- 查看和编辑 `ideas/*.md`
- 查看 `templates.json` 里的模板
- 从 Idea 创建原型
- 从模板创建原型
- 查看 `prototypes/` 下已有原型
- 打开原型目录
- 安装依赖
- 启动开发服务器

具体原型代码仍然在代码编辑器里写。

## 启动

在项目根目录执行：

```powershell
.\scripts\run-mvphub.ps1
```

或者直接执行：

```powershell
python .\scripts\mvphub.py
```

## 使用方式

### Ideas

- 左侧显示所有 `ideas/*.md`。
- 点选后右侧可以编辑内容。
- `保存 Idea` 会写回原 Markdown 文件。
- `新建 Idea` 会生成一个标准想法卡片。
- `从 Idea 创建原型` 会调用现有创建脚本，生成到 `prototypes/`。

### Templates

- 显示当前所有模板。
- 选中模板后可以查看模板信息。
- `用模板创建原型` 会输入项目名并生成新原型。

### Prototypes

- 显示 `prototypes/` 下已有原型。
- `打开目录` 用于进入项目文件夹。
- `安装依赖` 会在独立 PowerShell 窗口执行 `npm install`。
- `启动 Dev` 会在独立 PowerShell 窗口执行 `mvplab run dev`。

## 打包成 exe

先安装 PyInstaller：

```powershell
pip install pyinstaller
```

在项目根目录执行：

```powershell
pyinstaller --noconfirm --onefile --windowed --name MVPHub .\scripts\mvphub.py
```

生成位置：

```text
dist\MVPHub.exe
```

## 注意

- MVPHub 只是可视化入口，CLI 仍然保留。
- 创建原型仍然复用 `scripts/create-prototype.mjs`，避免两套创建逻辑不一致。
- 启动原型依赖 Node.js 和对应原型目录里的 `package.json`。
