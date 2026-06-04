# MVPHub v2 可视化工作台

MVPHub 是 `ai-mvp-lab` 的本地可视化管理入口。

它不是可视化编辑器，不负责写具体原型代码。它负责把当前命令行流程做成桌面界面：

- 查看和编辑 `ideas/*.md`
- 查看 `templates.json` 里的模板
- 新建、复制、编辑、移除模板配置
- 从 Idea 创建原型
- 从模板创建原型
- 查看 `prototypes/` 下已有原型
- 打开原型目录
- 打开代码编辑器
- 安装依赖
- 启动开发服务器
- 打开本地页面
- 创建和编辑 `feedback/*.md`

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

### Dashboard

- 显示 Ideas、Templates、Prototypes、Feedback 数量。
- 显示原型状态统计。
- 提供新建 Idea、从模板创建原型、刷新等常用入口。

### Ideas

- 左侧显示所有 `ideas/*.md`。
- 点选后右侧可以编辑内容。
- `保存 Idea` 会写回原 Markdown 文件。
- `新建 Idea` 会生成一个标准想法卡片。
- `从 Idea 创建原型` 会调用现有创建脚本，生成到 `prototypes/`。

### Templates

- 显示当前所有模板。
- 选中模板后可以查看模板信息。
- 可以直接编辑模板 ID、名称、描述、目录。
- `保存模板信息` 会写回 `templates.json`。
- `新建空模板` 会在 `templates/` 下创建一个空模板目录，并加入 `templates.json`。
- `复制当前模板` 会复制当前模板目录，适合基于旧模板改新模板。
- `移除模板配置` 只会从 `templates.json` 移除，不会删除模板目录，避免误删代码。
- `用模板创建原型` 会输入项目名并生成新原型。
- `打开模板配置` 会直接打开 `templates.json`。

### Prototypes

- 显示 `prototypes/` 下已有原型。
- `打开目录` 用于进入项目文件夹。
- `打开代码编辑器` 优先调用 `code` 命令，找不到时打开文件夹。
- `安装依赖` 会在独立 PowerShell 窗口执行 `npm install`。
- `启动 Dev` 会在独立 PowerShell 窗口执行 `mvplab run dev`。
- `打开本地页面` 默认打开 `http://localhost:5173/`，也可以输入其他端口。
- `新建反馈记录` 会基于当前原型创建一个反馈 Markdown 文件。

### Feedback

- 显示所有 `feedback/*.md`。
- 可以新建反馈记录。
- 可以直接编辑和保存反馈内容。
- 反馈仍然是普通 Markdown 文件，方便后续继续用编辑器处理。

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
