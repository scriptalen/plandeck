from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox, ttk
import webbrowser

ROOT_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.core import (
    add_app,
    add_task,
    load_apps,
    load_notes,
    load_tasks,
    save_apps,
    save_notes,
    save_tasks,
)


class PlanDeckApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("PlanDeck v0.1.0")
        self.root.geometry("800x560")
        self.root.minsize(680, 460)

        self.status_var = tk.StringVar(value="Hazır.")
        self.tasks = load_tasks()
        self.apps = load_apps()

        self._build_ui()
        self._load_notes_ui()
        self._refresh_tasks_ui()
        self._refresh_categories_ui()
        self._refresh_apps_ui()

    def _build_ui(self) -> None:
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=(10, 4))

        self.notes_tab = ttk.Frame(notebook, padding=10)
        self.tasks_tab = ttk.Frame(notebook, padding=10)
        self.apps_tab = ttk.Frame(notebook, padding=10)

        notebook.add(self.notes_tab, text="Notlarım")
        notebook.add(self.tasks_tab, text="Planlama & Hatırlatma")
        notebook.add(self.apps_tab, text="Resmî Siteler")

        self._build_notes_tab()
        self._build_tasks_tab()
        self._build_apps_tab()

        status_bar = ttk.Label(self.root, textvariable=self.status_var, anchor="w", padding=(10, 5))
        status_bar.pack(fill="x", side="bottom")

    # --- Sekme 1: Notlarım ---
    def _build_notes_tab(self) -> None:
        top = ttk.Frame(self.notes_tab)
        top.pack(fill="x", pady=(0, 8))
        ttk.Label(top, text="Hızlı Notlar (data/notes.txt)", font=("Segoe UI", 11, "bold")).pack(side="left")
        ttk.Button(top, text="Kaydet", command=self._save_notes_ui).pack(side="right")

        self.notes_text = tk.Text(self.notes_tab, wrap="word", font=("Consolas", 10))
        self.notes_text.pack(fill="both", expand=True)

    def _load_notes_ui(self) -> None:
        self.notes_text.delete("1.0", "end")
        self.notes_text.insert("1.0", load_notes())

    def _save_notes_ui(self) -> None:
        path = save_notes(self.notes_text.get("1.0", "end-1c"))
        self.status_var.set(f"Notlar kaydedildi: {path.name}")

    # --- Sekme 2: Planlama & Hatırlatma ---
    def _build_tasks_tab(self) -> None:
        form = ttk.Frame(self.tasks_tab)
        form.pack(fill="x", pady=(0, 8))

        ttk.Label(form, text="Görev:").pack(side="left")
        self.task_title_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.task_title_var, width=32).pack(side="left", padx=(4, 10))

        ttk.Label(form, text="Tarih/Saat:").pack(side="left")
        self.task_due_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.task_due_var, width=16).pack(side="left", padx=(4, 10))

        ttk.Label(form, text="Ara:").pack(side="left")
        self.task_search_var = tk.StringVar()
        task_search = ttk.Entry(form, textvariable=self.task_search_var, width=16)
        task_search.pack(side="left", padx=(4, 8))
        task_search.bind("<KeyRelease>", lambda _e: self._refresh_tasks_ui())

        ttk.Button(form, text="Ekle", command=self._add_task_ui).pack(side="left")

        columns = ("done", "due", "title")
        self.tasks_tree = ttk.Treeview(self.tasks_tab, columns=columns, show="headings", height=14)
        self.tasks_tree.heading("done", text="Durum")
        self.tasks_tree.heading("due", text="Zaman")
        self.tasks_tree.heading("title", text="Görev")
        self.tasks_tree.column("done", width=80, anchor="center")
        self.tasks_tree.column("due", width=150, anchor="w")
        self.tasks_tree.column("title", width=470, anchor="w")
        self.tasks_tree.pack(fill="both", expand=True)

        actions = ttk.Frame(self.tasks_tab)
        actions.pack(fill="x", pady=(8, 0))
        ttk.Button(actions, text="Tamamlandı / Geri Al", command=self._toggle_task_ui).pack(side="left", padx=(0, 6))
        ttk.Button(actions, text="Sil", command=self._delete_task_ui).pack(side="left")

    def _add_task_ui(self) -> None:
        title = self.task_title_var.get().strip()
        if not title:
            messagebox.showwarning("Eksik Bilgi", "Lütfen bir görev yaz.")
            return
        self.tasks = add_task(title, self.task_due_var.get())
        self.task_title_var.set("")
        self.task_due_var.set("")
        self._refresh_tasks_ui()
        self.status_var.set("Görev eklendi.")

    def _selected_task_index(self) -> int | None:
        selected = self.tasks_tree.selection()
        if not selected:
            return None
        try:
            return int(selected[0])
        except ValueError:
            return None

    def _toggle_task_ui(self) -> None:
        idx = self._selected_task_index()
        if idx is None or not (0 <= idx < len(self.tasks)):
            return
        self.tasks[idx]["done"] = not bool(self.tasks[idx].get("done"))
        save_tasks(self.tasks)
        self._refresh_tasks_ui()
        self.status_var.set("Görev durumu güncellendi.")

    def _delete_task_ui(self) -> None:
        idx = self._selected_task_index()
        if idx is None or not (0 <= idx < len(self.tasks)):
            return
        self.tasks.pop(idx)
        save_tasks(self.tasks)
        self._refresh_tasks_ui()
        self.status_var.set("Görev silindi.")

    def _refresh_tasks_ui(self) -> None:
        self.tasks_tree.delete(*self.tasks_tree.get_children())
        query = self.task_search_var.get().strip().lower() if hasattr(self, "task_search_var") else ""
        for idx, task in enumerate(self.tasks):
            title = str(task.get("title", ""))
            due = str(task.get("due", ""))
            if query and query not in title.lower() and query not in due.lower():
                continue
            status = "Tamam" if task.get("done") else "Bekliyor"
            self.tasks_tree.insert(
                "",
                "end",
                iid=str(idx),
                values=(status, due, title),
            )

    # --- Sekme 3: Resmî Siteler ---
    def _build_apps_tab(self) -> None:
        top = ttk.Frame(self.apps_tab)
        top.pack(fill="x", pady=(0, 8))

        ttk.Label(top, text="Kategori:").pack(side="left")
        self.category_var = tk.StringVar(value="Tümü")
        self.category_combo = ttk.Combobox(top, textvariable=self.category_var, state="readonly", width=20)
        self.category_combo.pack(side="left", padx=(4, 10))
        self.category_combo.bind("<<ComboboxSelected>>", lambda _e: self._refresh_apps_ui())

        ttk.Label(top, text="Ara:").pack(side="left")
        self.app_search_var = tk.StringVar()
        app_search = ttk.Entry(top, textvariable=self.app_search_var, width=20)
        app_search.pack(side="left", padx=(4, 10))
        app_search.bind("<KeyRelease>", lambda _e: self._refresh_apps_ui())

        ttk.Button(top, text="Listeyi Yenile", command=self._reload_apps_ui).pack(side="left")
        ttk.Button(top, text="Seçileni Sil", command=self._delete_selected_app).pack(side="right", padx=(6, 0))
        ttk.Button(top, text="Tarayıcıda Aç", command=self._open_selected_app).pack(side="right")

        columns = ("name", "category", "url")
        self.apps_tree = ttk.Treeview(self.apps_tab, columns=columns, show="headings", height=12)
        self.apps_tree.heading("name", text="Uygulama")
        self.apps_tree.heading("category", text="Kategori")
        self.apps_tree.heading("url", text="Resmî Web Sitesi")
        self.apps_tree.column("name", width=180, anchor="w")
        self.apps_tree.column("category", width=150, anchor="w")
        self.apps_tree.column("url", width=410, anchor="w")
        self.apps_tree.pack(fill="both", expand=True)
        self.apps_tree.bind("<Double-1>", lambda _e: self._open_selected_app())

        add_box = ttk.LabelFrame(self.apps_tab, text="Yeni Uygulama Web Sitesi Ekle", padding=8)
        add_box.pack(fill="x", pady=(10, 0))

        ttk.Label(add_box, text="Ad:").pack(side="left")
        self.app_name_var = tk.StringVar()
        ttk.Entry(add_box, textvariable=self.app_name_var, width=18).pack(side="left", padx=(4, 10))

        ttk.Label(add_box, text="Kategori:").pack(side="left")
        self.app_cat_var = tk.StringVar(value="Genel")
        ttk.Entry(add_box, textvariable=self.app_cat_var, width=16).pack(side="left", padx=(4, 10))

        ttk.Label(add_box, text="URL:").pack(side="left")
        self.app_url_var = tk.StringVar()
        ttk.Entry(add_box, textvariable=self.app_url_var, width=30).pack(side="left", padx=(4, 10))

        ttk.Button(add_box, text="Ekle", command=self._add_app_ui).pack(side="left")

    def _refresh_categories_ui(self) -> None:
        categories = ["Tümü"] + sorted({app["category"] for app in self.apps})
        self.category_combo["values"] = categories
        if self.category_var.get() not in categories:
            self.category_var.set("Tümü")

    def _reload_apps_ui(self) -> None:
        self.apps = load_apps()
        self._refresh_categories_ui()
        self._refresh_apps_ui()
        self.status_var.set("Uygulama listesi yeniden yüklendi.")

    def _refresh_apps_ui(self) -> None:
        self.apps_tree.delete(*self.apps_tree.get_children())
        selected_cat = self.category_var.get() if hasattr(self, "category_var") else "Tümü"
        query = self.app_search_var.get().strip().lower() if hasattr(self, "app_search_var") else ""
        for idx, app in enumerate(self.apps):
            if selected_cat != "Tümü" and app["category"] != selected_cat:
                continue
            haystack = f"{app['name']} {app['category']} {app['url']}".lower()
            if query and query not in haystack:
                continue
            self.apps_tree.insert("", "end", iid=str(idx), values=(app["name"], app["category"], app["url"]))

    def _add_app_ui(self) -> None:
        name = self.app_name_var.get().strip()
        category = self.app_cat_var.get().strip() or "Genel"
        url = self.app_url_var.get().strip()

        if not name or not url:
            messagebox.showwarning("Eksik Bilgi", "Uygulama adı ve web sitesi URL alanı boş olamaz.")
            return

        self.apps = add_app(name, category, url)
        self.app_name_var.set("")
        self.app_url_var.set("")
        self._refresh_categories_ui()
        self._refresh_apps_ui()
        self.status_var.set(f"Eklendi: {name}")

    def _delete_selected_app(self) -> None:
        selected = self.apps_tree.selection()
        if not selected:
            messagebox.showinfo("Seçim Yok", "Silmek için bir uygulama seç.")
            return
        try:
            idx = int(selected[0])
        except ValueError:
            return
        if 0 <= idx < len(self.apps):
            removed = self.apps.pop(idx)
            save_apps(self.apps)
            self._refresh_categories_ui()
            self._refresh_apps_ui()
            self.status_var.set(f"Silindi: {removed['name']}")

    def _open_selected_app(self) -> None:
        selected = self.apps_tree.selection()
        if not selected:
            messagebox.showinfo("Seçim Yok", "Açmak için bir uygulama seç.")
            return
        values = self.apps_tree.item(selected[0], "values")
        if len(values) >= 3 and values[2]:
            webbrowser.open(values[2])
            self.status_var.set(f"Açıldı: {values[0]}")


def main() -> None:
    root = tk.Tk()
    PlanDeckApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()