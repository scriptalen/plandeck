import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

NOTES_PATH = DATA_DIR / "notes.txt"
TASKS_PATH = DATA_DIR / "tasks.json"
APPS_PATH = DATA_DIR / "apps.json"

DEFAULT_APPS: list[dict[str, str]] = [
    {"name": "LocalSend", "category": "Sistem & Araçlar", "url": "https://localsend.org/"},
    {"name": "WizTree", "category": "Sistem & Araçlar", "url": "https://www.diskanalyzer.com/"},
    {"name": "7-Zip", "category": "Sistem & Araçlar", "url": "https://www.7-zip.org/"},
    {"name": "Bitwarden", "category": "Güvenlik", "url": "https://bitwarden.com/"},
    {"name": "LibreOffice", "category": "Ofis", "url": "https://www.libreoffice.org/"},
    {"name": "Google Chrome", "category": "Tarayıcı", "url": "https://www.google.com/chrome/"},
    {"name": "Python", "category": "Geliştirme", "url": "https://www.python.org/downloads/"},
    {"name": "Visual Studio Code", "category": "Geliştirme", "url": "https://code.visualstudio.com/"},
    {"name": "Git", "category": "Geliştirme", "url": "https://git-scm.com/downloads"},
    {"name": "GitHub Desktop", "category": "Geliştirme", "url": "https://desktop.github.com/"},
]


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_notes() -> str:
    ensure_data_dir()
    if not NOTES_PATH.is_file():
        NOTES_PATH.write_text("", encoding="utf-8")
        return ""
    return NOTES_PATH.read_text(encoding="utf-8")


def save_notes(content: str) -> Path:
    ensure_data_dir()
    NOTES_PATH.write_text(content, encoding="utf-8")
    return NOTES_PATH


def _read_json_list(path: Path, fallback: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ensure_data_dir()
    if not path.is_file():
        path.write_text(json.dumps(fallback, ensure_ascii=False, indent=2), encoding="utf-8")
        return list(fallback)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            return raw
    except Exception:
        pass
    return list(fallback)


def load_tasks() -> list[dict[str, Any]]:
    return _read_json_list(TASKS_PATH, [])


def save_tasks(tasks: list[dict[str, Any]]) -> Path:
    ensure_data_dir()
    TASKS_PATH.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    return TASKS_PATH


def add_task(title: str, due: str = "") -> list[dict[str, Any]]:
    tasks = load_tasks()
    tasks.append(
        {
            "id": int(datetime.now().timestamp() * 1000),
            "title": title.strip(),
            "due": due.strip(),
            "done": False,
        }
    )
    save_tasks(tasks)
    return tasks


def load_apps() -> list[dict[str, str]]:
    items = _read_json_list(APPS_PATH, DEFAULT_APPS)
    cleaned: list[dict[str, str]] = []
    for item in items:
        if isinstance(item, dict) and item.get("name") and item.get("url"):
            cleaned.append(
                {
                    "name": str(item["name"]),
                    "category": str(item.get("category", "Genel")),
                    "url": str(item["url"]),
                }
            )
    return cleaned or list(DEFAULT_APPS)


def save_apps(apps: list[dict[str, str]]) -> Path:
    ensure_data_dir()
    APPS_PATH.write_text(json.dumps(apps, ensure_ascii=False, indent=2), encoding="utf-8")
    return APPS_PATH


def add_app(name: str, category: str, url: str) -> list[dict[str, str]]:
    apps = load_apps()
    clean_url = url.strip()
    if clean_url and not clean_url.startswith(("http://", "https://")):
        clean_url = f"https://{clean_url}"
    apps.append(
        {
            "name": name.strip(),
            "category": category.strip() or "Genel",
            "url": clean_url,
        }
    )
    save_apps(apps)
    return apps