import json
import os
import shutil
import subprocess
import sys
import tkinter as tk
import webbrowser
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
FEEDBACK_DIR = ROOT / "feedback"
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


def run_once(command, cwd):
    return subprocess.run(command, cwd=str(cwd), text=True, shell=True, capture_output=True)


def run_in_window(command, cwd):
    # 长任务放到独立窗口，避免卡住 Hub 主界面。
    subprocess.Popen(
        ["powershell", "-NoExit", "-Command", command],
        cwd=str(cwd),
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )


class MvpHub(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MVPHub v2")
        self.geometry("1280x760")
        self.minsize(1080, 640)

        self.idea_files = []
        self.feedback_files = []
        self.templates = []
        self.prototype_dirs = []

        self.selected_idea = None
        self.selected_feedback = None
        self.selected_template = None
        self.selected_prototype = None

        self.build_ui()
        self.refresh_all()

    def build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=0)

        sidebar = ttk.Frame(self, padding=10)
        sidebar.grid(row=0, column=0, sticky="ns")

        ttk.Label(sidebar, text="MVPHub v2", font=("Microsoft YaHei UI", 16, "bold")).pack(anchor="w")
        ttk.Label(sidebar, text="本地原型工作台").pack(anchor="w", pady=(0, 14))

        ttk.Button(sidebar, text="刷新", command=self.refresh_all).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="打开项目目录", command=lambda: open_folder(ROOT)).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="打开代码编辑器", command=self.open_root_in_editor).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="打开 ideas", command=lambda: open_folder(IDEAS_DIR)).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="打开 prototypes", command=lambda: open_folder(PROTOTYPES_DIR)).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="打开 feedback", command=lambda: open_folder(FEEDBACK_DIR)).pack(fill="x", pady=4)

        tabs = ttk.Notebook(self)
        tabs.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)

        self.dashboard_tab = ttk.Frame(tabs, padding=10)
        self.idea_tab = ttk.Frame(tabs, padding=10)
        self.template_tab = ttk.Frame(tabs, padding=10)
        self.prototype_tab = ttk.Frame(tabs, padding=10)
        self.feedback_tab = ttk.Frame(tabs, padding=10)

        tabs.add(self.dashboard_tab, text="Dashboard")
        tabs.add(self.idea_tab, text="Ideas")
        tabs.add(self.template_tab, text="Templates")
        tabs.add(self.prototype_tab, text="Prototypes")
        tabs.add(self.feedback_tab, text="Feedback")

        self.build_dashboard_tab()
        self.build_ideas_tab()
        self.build_templates_tab()
        self.build_prototypes_tab()
        self.build_feedback_tab()

        self.log_text = tk.Text(self, height=5, wrap="word")
        self.log_text.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 10))
        self.log("MVPHub v2 已启动。")

    def build_dashboard_tab(self):
        self.dashboard_tab.columnconfigure(0, weight=1)

        self.summary_label = ttk.Label(
            self.dashboard_tab,
            text="",
            font=("Microsoft YaHei UI", 13, "bold"),
            justify="left",
        )
        self.summary_label.grid(row=0, column=0, sticky="w", pady=(0, 14))

        actions = ttk.LabelFrame(self.dashboard_tab, text="常用动作", padding=10)
        actions.grid(row=1, column=0, sticky="ew")

        ttk.Button(actions, text="新建 Idea", command=self.new_idea).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="从模板创建原型", command=self.create_from_template).pack(side="left", padx=8)
        ttk.Button(actions, text="刷新全部", command=self.refresh_all).pack(side="left", padx=8)

        tips = ttk.LabelFrame(self.dashboard_tab, text="当前定位", padding=10)
        tips.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        ttk.Label(
            tips,
            text=(
                "MVPHub 只管理想法、模板、原型和反馈。\n"
                "具体原型代码仍然在代码编辑器里写。\n"
                "CLI 仍然保留，GUI 只是接管常用操作入口。"
            ),
            justify="left",
        ).pack(anchor="w")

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
        ttk.Button(left, text="保存 Idea", command=self.save_idea).pack(fill="x", pady=4)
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

    def build_templates_tab(self):
        self.template_tab.columnconfigure(1, weight=1)
        self.template_tab.rowconfigure(0, weight=1)

        left = ttk.Frame(self.template_tab)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        ttk.Label(left, text="模板").pack(anchor="w")
        self.template_list = tk.Listbox(left, width=34)
        self.template_list.pack(fill="y", expand=True)
        self.template_list.bind("<<ListboxSelect>>", self.on_template_select)

        ttk.Button(left, text="新建空模板", command=self.new_empty_template).pack(fill="x", pady=(8, 4))
        ttk.Button(left, text="复制当前模板", command=self.copy_selected_template).pack(fill="x", pady=4)
        ttk.Button(left, text="保存模板信息", command=self.save_template_info).pack(fill="x", pady=4)
        ttk.Button(left, text="移除模板配置", command=self.remove_selected_template).pack(fill="x", pady=4)
        ttk.Button(left, text="用模板创建原型", command=self.create_from_template).pack(fill="x", pady=4)
        ttk.Button(left, text="打开模板目录", command=self.open_selected_template).pack(fill="x", pady=4)
        ttk.Button(left, text="打开模板配置", command=lambda: os.startfile(TEMPLATES_FILE)).pack(fill="x", pady=4)

        right = ttk.Frame(self.template_tab)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.columnconfigure(1, weight=1)

        form = ttk.LabelFrame(right, text="模板信息", padding=10)
        form.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="ID").grid(row=0, column=0, sticky="w", pady=3)
        self.template_id_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.template_id_var).grid(row=0, column=1, sticky="ew", pady=3)

        ttk.Label(form, text="名称").grid(row=1, column=0, sticky="w", pady=3)
        self.template_name_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.template_name_var).grid(row=1, column=1, sticky="ew", pady=3)

        ttk.Label(form, text="描述").grid(row=2, column=0, sticky="w", pady=3)
        self.template_desc_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.template_desc_var).grid(row=2, column=1, sticky="ew", pady=3)

        ttk.Label(form, text="目录").grid(row=3, column=0, sticky="w", pady=3)
        self.template_path_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.template_path_var).grid(row=3, column=1, sticky="ew", pady=3)

        self.template_detail = tk.Text(right, height=10, wrap="word")
        self.template_detail.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.template_detail.configure(state="disabled")

    def build_prototypes_tab(self):
        self.prototype_tab.columnconfigure(1, weight=1)
        self.prototype_tab.rowconfigure(0, weight=1)

        left = ttk.Frame(self.prototype_tab)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        ttk.Label(left, text="原型项目").pack(anchor="w")
        self.prototype_list = tk.Listbox(left, width=34)
        self.prototype_list.pack(fill="y", expand=True)
        self.prototype_list.bind("<<ListboxSelect>>", self.on_prototype_select)

        ttk.Button(left, text="打开目录", command=self.open_selected_prototype).pack(fill="x", pady=(8, 4))
        ttk.Button(left, text="打开代码编辑器", command=self.open_selected_prototype_in_editor).pack(fill="x", pady=4)
        ttk.Button(left, text="安装依赖", command=self.install_selected_prototype).pack(fill="x", pady=4)
        ttk.Button(left, text="启动 Dev", command=self.dev_selected_prototype).pack(fill="x", pady=4)
        ttk.Button(left, text="打开本地页面", command=self.open_local_page).pack(fill="x", pady=4)
        ttk.Button(left, text="新建反馈记录", command=self.new_feedback_for_prototype).pack(fill="x", pady=4)

        right = ttk.Frame(self.prototype_tab)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        self.prototype_title = ttk.Label(right, text="未选择原型", font=("Microsoft YaHei UI", 12, "bold"))
        self.prototype_title.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.prototype_detail = tk.Text(right, wrap="word")
        self.prototype_detail.grid(row=1, column=0, sticky="nsew")
        self.prototype_detail.configure(state="disabled")

    def build_feedback_tab(self):
        self.feedback_tab.columnconfigure(1, weight=1)
        self.feedback_tab.rowconfigure(0, weight=1)

        left = ttk.Frame(self.feedback_tab)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        ttk.Label(left, text="反馈记录").pack(anchor="w")
        self.feedback_list = tk.Listbox(left, width=32)
        self.feedback_list.pack(fill="y", expand=True)
        self.feedback_list.bind("<<ListboxSelect>>", self.on_feedback_select)

        ttk.Button(left, text="新建反馈", command=self.new_feedback).pack(fill="x", pady=(8, 4))
        ttk.Button(left, text="保存反馈", command=self.save_feedback).pack(fill="x", pady=4)
        ttk.Button(left, text="打开文件", command=self.open_selected_feedback).pack(fill="x", pady=4)

        right = ttk.Frame(self.feedback_tab)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        self.feedback_title = ttk.Label(right, text="未选择反馈", font=("Microsoft YaHei UI", 12, "bold"))
        self.feedback_title.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.feedback_editor = tk.Text(right, wrap="word", undo=True)
        self.feedback_editor.grid(row=1, column=0, sticky="nsew")

    def log(self, message):
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)

    def selected_index(self, listbox):
        selection = listbox.curselection()
        return selection[0] if selection else None

    def refresh_all(self):
        self.load_ideas()
        self.load_templates()
        self.load_prototypes()
        self.load_feedback()
        self.update_dashboard()
        self.log("已刷新。")

    def update_dashboard(self):
        statuses = {}
        for path in self.prototype_dirs:
            mvp = self.read_mvp_json(path)
            status = mvp.get("status", "unknown")
            statuses[status] = statuses.get(status, 0) + 1

        status_text = "，".join([f"{key}: {value}" for key, value in statuses.items()]) or "暂无"
        self.summary_label.configure(
            text=(
                f"Ideas: {len(self.idea_files)}\n"
                f"Templates: {len(self.templates)}\n"
                f"Prototypes: {len(self.prototype_dirs)}\n"
                f"Feedback: {len(self.feedback_files)}\n"
                f"Prototype 状态: {status_text}"
            )
        )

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

    def save_templates_config(self):
        write_text(TEMPLATES_FILE, json.dumps({"templates": self.templates}, ensure_ascii=False, indent=2) + "\n")

    def load_prototypes(self):
        PROTOTYPES_DIR.mkdir(exist_ok=True)
        self.prototype_dirs = sorted([p for p in PROTOTYPES_DIR.iterdir() if p.is_dir()])
        self.prototype_list.delete(0, tk.END)
        for path in self.prototype_dirs:
            mvp = self.read_mvp_json(path)
            status = mvp.get("status", "unknown")
            self.prototype_list.insert(tk.END, f"{path.name}  [{status}]")

    def load_feedback(self):
        FEEDBACK_DIR.mkdir(exist_ok=True)
        self.feedback_files = sorted([p for p in FEEDBACK_DIR.glob("*.md") if p.name.lower() != "readme.md"])
        self.feedback_list.delete(0, tk.END)
        for path in self.feedback_files:
            self.feedback_list.insert(tk.END, path.name)

    def read_mvp_json(self, prototype_path):
        mvp_file = prototype_path / "mvp.json"
        if not mvp_file.exists():
            return {}
        try:
            return json.loads(read_text(mvp_file))
        except json.JSONDecodeError:
            return {}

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
        self.log(f"已保存 Idea：{self.selected_idea.name}")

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
        self.log(f"已创建 Idea：{target.name}")

    def create_from_idea(self):
        if not self.selected_idea:
            messagebox.showinfo("提示", "请先选择一个 Idea。")
            return
        result = run_once(f'node "{CREATE_SCRIPT}" --idea "{self.selected_idea.name}"', ROOT)
        if result.returncode == 0:
            self.refresh_all()
            self.log(result.stdout.strip() or "已从 Idea 创建原型。")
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
        self.template_id_var.set(self.selected_template.get("id", ""))
        self.template_name_var.set(self.selected_template.get("name", ""))
        self.template_desc_var.set(self.selected_template.get("description", ""))
        self.template_path_var.set(self.selected_template.get("path", ""))
        self.template_detail.configure(state="normal")
        self.template_detail.delete("1.0", tk.END)
        self.template_detail.insert("1.0", json.dumps(self.selected_template, ensure_ascii=False, indent=2))
        self.template_detail.configure(state="disabled")

    def template_form_data(self):
        template_id = self.template_id_var.get().strip()
        template_name = self.template_name_var.get().strip()
        template_desc = self.template_desc_var.get().strip()
        template_path = self.template_path_var.get().strip() or template_id

        if not template_id:
            messagebox.showerror("错误", "模板 ID 不能为空。")
            return None

        return {
            "id": template_id,
            "name": template_name or template_id,
            "description": template_desc,
            "path": template_path,
        }

    def save_template_info(self):
        if not self.selected_template:
            messagebox.showinfo("提示", "请先选择一个模板。")
            return

        data = self.template_form_data()
        if not data:
            return

        old_id = self.selected_template.get("id", "")
        if data["id"] != old_id and any(item.get("id") == data["id"] for item in self.templates):
            messagebox.showerror("错误", "这个模板 ID 已经存在。")
            return

        self.selected_template.update(data)
        self.save_templates_config()
        self.refresh_all()
        self.log(f"已保存模板信息：{data['id']}")

    def new_empty_template(self):
        template_id = simpledialog.askstring("新建空模板", "输入模板 ID，例如 game-card-demo")
        if not template_id:
            return
        template_id = template_id.strip()

        if any(item.get("id") == template_id for item in self.templates):
            messagebox.showerror("错误", "这个模板 ID 已经存在。")
            return

        template_path = ROOT / "templates" / template_id
        if template_path.exists():
            messagebox.showerror("错误", "这个模板目录已经存在。")
            return

        template_path.mkdir(parents=True)
        write_text(template_path / "README.md", f"# {template_id}\n\n这个模板还没有内容。\n")

        self.templates.append({
            "id": template_id,
            "name": template_id,
            "description": "",
            "path": template_id,
        })
        self.save_templates_config()
        self.refresh_all()
        self.log(f"已新建空模板：{template_id}")

    def copy_selected_template(self):
        if not self.selected_template:
            messagebox.showinfo("提示", "请先选择一个模板。")
            return

        new_id = simpledialog.askstring("复制模板", "输入新模板 ID")
        if not new_id:
            return
        new_id = new_id.strip()

        if any(item.get("id") == new_id for item in self.templates):
            messagebox.showerror("错误", "这个模板 ID 已经存在。")
            return

        source = ROOT / "templates" / self.selected_template.get("path", "")
        target = ROOT / "templates" / new_id

        if not source.exists():
            messagebox.showerror("错误", "当前模板目录不存在。")
            return
        if target.exists():
            messagebox.showerror("错误", "目标模板目录已经存在。")
            return

        shutil.copytree(source, target)
        self.templates.append({
            "id": new_id,
            "name": f"{self.selected_template.get('name', new_id)} Copy",
            "description": self.selected_template.get("description", ""),
            "path": new_id,
        })
        self.save_templates_config()
        self.refresh_all()
        self.log(f"已复制模板：{new_id}")

    def remove_selected_template(self):
        if not self.selected_template:
            messagebox.showinfo("提示", "请先选择一个模板。")
            return

        template_id = self.selected_template.get("id", "")
        ok = messagebox.askyesno(
            "移除模板配置",
            f"确认从 templates.json 移除 {template_id}？\n模板目录不会被删除。",
        )
        if not ok:
            return

        self.templates = [item for item in self.templates if item.get("id") != template_id]
        self.selected_template = None
        self.save_templates_config()
        self.refresh_all()
        self.log(f"已移除模板配置：{template_id}")

    def create_from_template(self):
        template = self.selected_template
        if not template and self.templates:
            template = self.templates[0]

        if not template:
            messagebox.showinfo("提示", "没有可用模板。")
            return

        name = simpledialog.askstring("创建原型", f"输入原型项目名\n模板：{template.get('id', '')}")
        if not name:
            return

        result = run_once(f'node "{CREATE_SCRIPT}" "{template.get("id", "")}" "{name}"', ROOT)
        if result.returncode == 0:
            self.refresh_all()
            self.log(result.stdout.strip() or "已从模板创建原型。")
            messagebox.showinfo("完成", result.stdout.strip() or "原型已创建。")
        else:
            messagebox.showerror("创建失败", result.stderr.strip() or result.stdout.strip())

    def open_selected_template(self):
        if not self.selected_template:
            messagebox.showinfo("提示", "请先选择一个模板。")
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

    def open_root_in_editor(self):
        self.open_in_editor(ROOT)

    def open_selected_prototype_in_editor(self):
        if not self.selected_prototype:
            messagebox.showinfo("提示", "请先选择一个原型。")
            return
        self.open_in_editor(self.selected_prototype)

    def open_in_editor(self, path):
        result = run_once(f'code "{path}"', ROOT)
        if result.returncode != 0:
            open_folder(path)
            self.log("未找到 code 命令，已改为打开文件夹。")
        else:
            self.log(f"已打开代码编辑器：{path}")

    def install_selected_prototype(self):
        if not self.selected_prototype:
            messagebox.showinfo("提示", "请先选择一个原型。")
            return
        run_in_window("npm install", self.selected_prototype)
        self.log(f"开始安装依赖：{self.selected_prototype.name}")

    def dev_selected_prototype(self):
        if not self.selected_prototype:
            messagebox.showinfo("提示", "请先选择一个原型。")
            return
        run_in_window("mvplab run dev", self.selected_prototype)
        self.log(f"开始启动 Dev：{self.selected_prototype.name}")

    def open_local_page(self):
        port = simpledialog.askstring("打开本地页面", "输入端口", initialvalue="5173")
        if not port:
            return
        webbrowser.open(f"http://localhost:{port}/")
        self.log(f"已打开 http://localhost:{port}/")

    def on_feedback_select(self, _event=None):
        index = self.selected_index(self.feedback_list)
        if index is None:
            return
        self.selected_feedback = self.feedback_files[index]
        self.feedback_title.configure(text=self.selected_feedback.name)
        self.feedback_editor.delete("1.0", tk.END)
        self.feedback_editor.insert("1.0", read_text(self.selected_feedback))

    def save_feedback(self):
        if not self.selected_feedback:
            messagebox.showinfo("提示", "请先选择一个反馈记录。")
            return
        write_text(self.selected_feedback, self.feedback_editor.get("1.0", tk.END).rstrip() + "\n")
        self.log(f"已保存反馈：{self.selected_feedback.name}")

    def new_feedback(self):
        name = simpledialog.askstring("新建反馈", "输入文件名，例如 dodge-core-feedback.md")
        if not name:
            return
        self.create_feedback_file(name)

    def new_feedback_for_prototype(self):
        if not self.selected_prototype:
            messagebox.showinfo("提示", "请先选择一个原型。")
            return
        self.create_feedback_file(f"{self.selected_prototype.name}-feedback.md")

    def create_feedback_file(self, name):
        if not name.endswith(".md"):
            name += ".md"

        target = FEEDBACK_DIR / name
        if target.exists():
            messagebox.showerror("错误", "这个反馈文件已经存在。")
            return

        today_note = (
            "# 反馈记录\n\n"
            "## 关联原型\n\n"
            f"{self.selected_prototype.name if self.selected_prototype else ''}\n\n"
            "## 发布信息\n\n"
            "- 发布时间：\n"
            "- 平台：\n"
            "- 链接：\n\n"
            "## 数据\n\n"
            "- 播放/点击：\n"
            "- 点赞：\n"
            "- 收藏：\n"
            "- 评论：\n"
            "- 是否有人追问：\n\n"
            "## 关键评论\n\n\n"
            "## 结论\n\n"
            "继续 / 修改 / 放弃\n"
        )
        write_text(target, today_note)
        self.refresh_all()
        self.log(f"已创建反馈：{target.name}")

    def open_selected_feedback(self):
        if self.selected_feedback:
            os.startfile(self.selected_feedback)


if __name__ == "__main__":
    if sys.platform != "win32":
        print("MVPHub 当前按 Windows 环境实现。")
    app = MvpHub()
    app.mainloop()
