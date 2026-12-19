# PlanDeck

Python ve `tkinter` ile geliştirilmiş hafif bir masaüstü not alma, görev planlama ve resmî uygulama bağlantıları yöneticisi.

## Özellikler

- **Notlarım:** Hızlı not alma ve `data/notes.txt` üzerine kalıcı kayıt.
- **Planlama & Hatırlatma:** Görev ekleme, tamamlama/geri alma, silme ve anlık arama (`data/tasks.json`).
- **Resmî Siteler:** 10 varsayılan araçla (LocalSend, WizTree, 7-Zip, Bitwarden, LibreOffice, Google Chrome, Python, Visual Studio Code, Git, GitHub Desktop) kategori filtreleme, arama, tarayıcıda açma ve arayüzden ekleme/silme (`data/apps.json`).
- **PyInstaller Uyumu:** Donmuş (`.exe`) çalışmada `sys.frozen` ile `data/` klasörünü yürütülebilir dosyanın yanından okur.

## Proje Yapısı

```text
plandeck/
├── data/
│   ├── apps.json
│   ├── notes.txt
│   └── tasks.json
├── src/
│   ├── __init__.py
│   ├── app.py
│   └── core.py
├── .gitignore
└── README.md
