import json
import os
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk


def find_root():
    starts = [Path.cwd()]
    if getattr(sys, "frozen", False):
        starts.append(Path(sys.executable).resolve().parent)
    starts.append(Path(__file__).resolve().parent)

    for start in starts:
        for path in [start, *start.parents]:
            if (path / "templates.json").exists() and (path / "scripts" / "create-prototype.mjs").exists():
                return path

    return Path(__file__).resolve().parents[1]


ROOT = find_root()
IDEAS_DIR = ROOT / "ideas"
TEMPLATES_FILE = ROOT / "templates.json"
PROTOTYPES_DIR = ROOT / "prototypes"
CREATE_SCRIPT = ROOT / "scripts" / "create-prototype.mjs"


def read_text(path):
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def open_folder(path):
    os.startfile(path)


def run_in_window(command, cwd):
    # 用独立 PowerShell 窗口执行长任务，避免卡住 Hub 主界面。
    subprocess.Popen(
        ["powershell", "-NoExit", "-Command", command],
        cwd=str(cwd),
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )


def run_once(command, cwd):
    return subprocess.run(
        command,
        cwd=str(cwd),
        text=True,
        shell=True,
        capture_output=True,
    )


class MvpHub(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MVPHub")
        self.geometry("1180x720")
        self.minsize(960, 600)

        self.idea_files = []
        self.templates = []
        self.prototype_dirs = []

        self.selected_idea = None
        self.selected_template = None
        self.selected_prototype = None

        self.build_ui()
        self.refresh_all()

    def build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(self, padding=10)
        sidebar.grid(row=0, column=0, sticky="ns")

        ttk.Label(sidebar, text="MVPHub", font=("Microsoft YaHei UI", 16, "bold")).pack(anchor="w")
        ttk.Label(sidebar, text="本地原型工作台").pack(anchor="w", pady=(0, 14))

        ttk.Button(sidebar, text="刷新", command=self.refresh_all).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="打开项目目录", command=lambda: open_folder(ROOT)).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="打开 ideas", command=lambda: open_folder(IDEAS_DIR)).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="打开 prototypes", command=lambda: open_folder(PROTOTYPES_DIR)).pack(fill="x", pady=4)

        tabs = ttk.Notebook(self)
        tabs.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)

        self.idea_tab = ttk.Frame(tabs, padding=10)
        self.template_tab = ttk.Frame(tabs, padding=10)
        self.prototype_tab = ttk.Frame(tabs, padding=10)

        tabs.add(self.idea_tab, text="Ideas")
        tabs.add(self.template_tab, text="Templates")
        tabs.add(self.prototype_tab, text="Prototypes")

        self.build_ideas_tab()
        self.build_templates_tab()
        self.build_prototypes_tab()

    def build_ideas_tab(self):
        self.idea_tab.columnconfigure(1, weight=1)
        self.idea_tab.rowconfigure(0, weight=1)

        left = ttk.Frame(self.idea_tab)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        ttk.Label(left, text="想法卡片").pack(anchor="w")
        self.idea_list = tk.Listbox(left, width=30)
        self.idea_list.pack(fill="y", expand=True)
        self.idea_list.bind("<<ListboxSelect>>", self.on_idea_select)

        ttk.Button(left, text="新建 Idea", command=self.new_idea).pack(fill="x", pady=(8, 4))
        ttk.Button(left, text="从 Idea 创建原型", command=self.create_from_idea).pack(fill="x", pady=4)
        ttk.Button(left, text="打开文件", command=self.open_selected_idea).pack(fill="x", pady=4)

        right = ttk.Frame(self.idea_tab)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        self.idea_title = ttk.Label(right, text="未选择 Idea", font=("Microsoft YaHei UI", 12, "bold"))
        self.idea_title.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.idea_editor = tk.Text(right, wrap="word", undo=True)
        self.idea_editor.grid(row=1, column=0, sticky="nsew")

        actions = ttk.Frame(right)
        actions.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(actions, text="保存 Idea", command=self.save_idea).pack(side="left")
        ttk.Button(actions, text="重新读取", command=self.load_selected_idea).pack(side="left", padx=8)

    def build_templates_tab(self):
        self.template_tab.columnconfigure(1, weight=1)
        self.template_tab.rowconfigure(0, weight=1)

        left = ttk.Frame(self.template_tab)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        ttk.Label(left, text="模板").pack(anchor="w")
        self.template_list = tk.Listbox(left, width=32)
        self.template_list.pack(fill="y", expand=True)
        self.template_list.bind("<<ListboxSelect>>", self.on_template_select)

        ttk.Button(left, text="用模板创建原型", command=self.create_from_template).pack(fill="x", pady=(8, 4))
        ttk.Button(left, text="打开模板目录", command=self.open_selected_template).pack(fill="x", pady=4)

        right = ttk.Frame(self.template_tab)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)

        self.template_detail = tk.Text(right, height=12, wrap="word")
        self.template_detail.grid(row=0, column=0, sticky="ew")
        self.template_detail.configure(state="disabled")

    def build_prototypes_tab(self):
        self.prototype_tab.columnconfigure(1, weight=1)
        self.prototype_tab.rowconfigure(0, weight=1)

        left = ttk.Frame(self.prototype_tab)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        ttk.Label(left, text="原型项目").pack(anchor="w")
        self.prototype_list = tk.Listbox(left, width=32)
        self.prototype_list.pack(fill="y", expand=True)
        self.prototype_list.bind("<<ListboxSelect>>", self.on_prototype_select)

        ttk.Button(left, text="打开目录", command=self.open_selected_prototype).pack(fill="x", pady=(8, 4))
        ttk.Button(left, text="安装依赖", command=self.install_selected_prototype).pack(fill="x", pady=4)
        ttk.Button(left, text="启动 Dev", command=self.dev_selected_prototype).pack(fill="x", pady=4)

        right = ttk.Frame(self.prototype_tab)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        self.prototype_title = ttk.Label(right, text="未选择原型", font=("Microsoft YaHei UI", 12, "bold"))
        self.prototype_title.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.prototype_detail = tk.Text(right, wrap="word")
        self.prototype_detail.grid(row=1, column=0, sticky="nsew")
        self.prototype_detail.configure(state="disabled")

    def refresh_all(self):
        self.load_ideas()
        self.load_templates()
        self.load_prototypes()

    def load_ideas(self):
        IDEAS_DIR.mkdir(exist_ok=True)
        self.idea_files = sorted([p for p in IDEAS_DIR.glob("*.md") if p.name.lower() != "readme.md"])
        self.idea_list.delete(0, tk.END)
        for path in self.idea_files:
            self.idea_list.insert(tk.END, path.name)

    def load_templates(self):
        data = json.loads(read_text(TEMPLATES_FILE))
        self.templates = data.get("templates", [])
        self.template_list.delete(0, tk.END)
        for item in self.templates:
            self.template_list.insert(tk.END, f"{item.get('id', '')} - {item.get('name', '')}")

    def load_prototypes(self):
        PROTOTYPES_DIR.mkdir(exist_ok=True)
        self.prototype_dirs = sorted([p for p in PROTOTYPES_DIR.iterdir() if p.is_dir()])
        self.prototype_list.delete(0, tk.END)
        for path in self.prototype_dirs:
            self.prototype_list.insert(tk.END, path.name)

    def selected_index(self, listbox):
        selection = listbox.curselection()
        return selection[0] if selection else None

    def on_idea_select(self, _event=None):
        index = self.selected_index(self.idea_list)
        if index is None:
            return
        self.selected_idea = self.idea_files[index]
        self.load_selected_idea()

    def load_selected_idea(self):
        if not self.selected_idea:
            return
        self.idea_title.configure(text=self.selected_idea.name)
        self.idea_editor.delete("1.0", tk.END)
        self.idea_editor.insert("1.0", read_text(self.selected_idea))

    def save_idea(self):
        if not self.selected_idea:
            messagebox.showinfo("提示", "请先选择一个 Idea。")
            return
        write_text(self.selected_idea, self.idea_editor.get("1.0", tk.END).rstrip() + "\n")
        messagebox.showinfo("完成", "Idea 已保存。")

    def new_idea(self):
        name = simpledialog.askstring("新建 Idea", "输入文件名，例如 002-my-game.md")
        if not name:
            return
        if not name.endswith(".md"):
            name += ".md"

        target = IDEAS_DIR / name
        if target.exists():
            messagebox.showerror("错误", "这个 Idea 文件已经存在。")
            return

        template = (
            "# 新想法\n\n"
            "## 项目名\n\n"
            "your-project\n\n"
            "## 一句话\n\n\n"
            "## 核心假设\n\n\n"
            "## 核心钩子\n\n\n"
            "## 目标对象\n\n\n"
            "## 验证问题\n\n\n"
            "## 最小闭环\n\n"
            "- 开始：\n"
            "- 操作：\n"
            "- 反馈：\n"
            "- 成功/失败：\n"
            "- 是否想重来/继续：\n\n"
            "## 5-15 秒视频画面\n\n\n"
            "## 选择模板\n\n"
            "game-2d-phaser\n\n"
            "## 反馈记录\n\n"
            "- 发布时间：\n"
            "- 平台：\n"
            "- 播放/点击：\n"
            "- 收藏/评论：\n"
            "- 是否有人追问：\n\n"
            "## 结论\n\n"
            "继续 / 修改 / 放弃\n"
        )
        write_text(target, template)
        self.refresh_all()
        messagebox.showinfo("完成", f"已创建 {target.name}")

    def create_from_idea(self):
        if not self.selected_idea:
            messagebox.showinfo("提示", "请先选择一个 Idea。")
            return
        result = run_once(f'node "{CREATE_SCRIPT}" --idea "{self.selected_idea.name}"', ROOT)
        if result.returncode == 0:
            self.refresh_all()
            messagebox.showinfo("完成", result.stdout.strip() or "原型已创建。")
        else:
            messagebox.showerror("创建失败", result.stderr.strip() or result.stdout.strip())

    def open_selected_idea(self):
        if self.selected_idea:
            os.startfile(self.selected_idea)

    def on_template_select(self, _event=None):
        index = self.selected_index(self.template_list)
        if index is None:
            return
        self.selected_template = self.templates[index]
        self.template_detail.configure(state="normal")
        self.template_detail.delete("1.0", tk.END)
        self.template_detail.insert(
            "1.0",
            json.dumps(self.selected_template, ensure_ascii=False, indent=2),
        )
        self.template_detail.configure(state="disabled")

    def create_from_template(self):
        if not self.selected_template:
            messagebox.showinfo("提示", "请先选择一个模板。")
            return
        name = simpledialog.askstring("创建原型", "输入原型项目名")
        if not name:
            return
        template_id = self.selected_template.get("id", "")
        result = run_once(f'node "{CREATE_SCRIPT}" "{template_id}" "{name}"', ROOT)
        if result.returncode == 0:
            self.refresh_all()
            messagebox.showinfo("完成", result.stdout.strip() or "原型已创建。")
        else:
            messagebox.showerror("创建失败", result.stderr.strip() or result.stdout.strip())

    def open_selected_template(self):
        if not self.selected_template:
            return
        template_path = ROOT / "templates" / self.selected_template.get("path", "")
        if template_path.exists():
            open_folder(template_path)

    def on_prototype_select(self, _event=None):
        index = self.selected_index(self.prototype_list)
        if index is None:
            return
        self.selected_prototype = self.prototype_dirs[index]
        self.prototype_title.configure(text=self.selected_prototype.name)
        mvp_file = self.selected_prototype / "mvp.json"
        package_file = self.selected_prototype / "package.json"
        content = ""
        if mvp_file.exists():
            content += "mvp.json\n"
            content += read_text(mvp_file)
        if package_file.exists():
            content += "\n\npackage.json\n"
            content += read_text(package_file)
        self.prototype_detail.configure(state="normal")
        self.prototype_detail.delete("1.0", tk.END)
        self.prototype_detail.insert("1.0", content)
        self.prototype_detail.configure(state="disabled")

    def open_selected_prototype(self):
        if self.selected_prototype:
            open_folder(self.selected_prototype)

    def install_selected_prototype(self):
        if not self.selected_prototype:
            messagebox.showinfo("提示", "请先选择一个原型。")
            return
        run_in_window("npm install", self.selected_prototype)

    def dev_selected_prototype(self):
        if not self.selected_prototype:
            messagebox.showinfo("提示", "请先选择一个原型。")
            return
        run_in_window("mvplab run dev", self.selected_prototype)


if __name__ == "__main__":
    if sys.platform != "win32":
        print("MVPHub 当前按 Windows 环境实现。")
    app = MvpHub()
    app.mainloop()
