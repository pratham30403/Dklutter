import customtkinter as ctk
from tkinter import filedialog, messagebox
import os, shutil, json

# =====================================================
# FILES
# =====================================================
import os

APP_DIR = os.path.join(os.getenv("LOCALAPPDATA"), "DKlutter")
os.makedirs(APP_DIR, exist_ok=True)

RULES_FILE = os.path.join(APP_DIR, "custom_rules.json")
HISTORY_FILE = os.path.join(APP_DIR, "history.json")
SETTINGS_FILE = os.path.join(APP_DIR, "settings.json")

selected_folder = ""
textbox = None
folder_label = None
app = None

# =====================================================
# DEFAULT TYPES
# =====================================================
DEFAULT_TYPES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov"],
    "Music": [".mp3", ".wav"],
    "Archives": [".zip", ".rar", ".7z"],
    "Software": [".exe", ".msi"]
}

# =====================================================
# LOAD SETTINGS
# =====================================================
if os.path.exists(SETTINGS_FILE):
    with open(SETTINGS_FILE, "r") as f:
        SETTINGS = json.load(f)
else:
    SETTINGS = {
        "mode": "dark",
        "theme": "blue",
        "glass": "normal"
    }

# =====================================================
# LOAD RULES
# =====================================================
if os.path.exists(RULES_FILE):
    with open(RULES_FILE, "r") as f:
        CUSTOM_RULES = json.load(f)
else:
    CUSTOM_RULES = {}

# =====================================================
# HELPERS
# =====================================================
def save_settings():
    with open(SETTINGS_FILE, "w") as f:
        json.dump(SETTINGS, f, indent=4)

def save_rules():
    with open(RULES_FILE, "w") as f:
        json.dump(CUSTOM_RULES, f, indent=4)

def log(msg):
    textbox.insert("end", msg + "\n")
    textbox.see("end")

# =====================================================
# GLASS THEMES
# =====================================================
def get_colors():
    mode = SETTINGS["mode"]
    glass = SETTINGS["glass"]

    # ----- NORMAL THEMES -----
    if glass == "normal":
        if mode == "dark":
            return {
                "window_alpha": 1.0,
                "header": "#2b2b2b",
                "toolbar": "#2b2b2b",
                "textbox": "#1f1f1f",
                "border": "#3b3b3b",
                "footer": "gray"
            }
        else:
            return {
                "window_alpha": 1.0,
                "header": "#f1f1f1",
                "toolbar": "#f1f1f1",
                "textbox": "#ffffff",
                "border": "#d0d0d0",
                "footer": "gray"
            }

    # ----- FROSTED DARK -----
    if glass == "frosted_dark":
        return {
            "window_alpha": 0.96,
            "header": "#2d2d2d",
            "toolbar": "#303030",
            "textbox": "#222222",
            "border": "#5a5a5a",
            "footer": "#9a9a9a"
        }

    # ----- FROSTED LIGHT -----
    return {
        "window_alpha": 0.95,
        "header": "#f5f5f5",
        "toolbar": "#f2f2f2",
        "textbox": "#ffffff",
        "border": "#d9d9d9",
        "footer": "#7a7a7a"
    }

# =====================================================
# FILE FUNCTIONS
# =====================================================
def choose_folder():
    global selected_folder
    folder = filedialog.askdirectory()
    if folder:
        selected_folder = folder
        folder_label.configure(text=folder)
        log(f"📂 Selected: {folder}")

def get_category(filename):
    ext = os.path.splitext(filename)[1].lower()

    if ext in CUSTOM_RULES:
        return CUSTOM_RULES[ext]

    for category, exts in DEFAULT_TYPES.items():
        if ext in exts:
            return category

    return "Others"

def organize():
    if not selected_folder:
        messagebox.showwarning("Warning", "Select a folder first.")
        return

    moved = []
    count = 0

    for file in os.listdir(selected_folder):
        src = os.path.join(selected_folder, file)

        if os.path.isdir(src):
            continue

        category = get_category(file)
        dst_folder = os.path.join(selected_folder, category)
        os.makedirs(dst_folder, exist_ok=True)

        dst = os.path.join(dst_folder, file)

        try:
            shutil.move(src, dst)
            moved.append({"from": dst, "to": src})
            count += 1
            log(f"✔ {file} → {category}")
        except Exception as e:
            log(f"✖ {file}: {e}")

    with open(HISTORY_FILE, "w") as f:
        json.dump(moved, f, indent=4)

    messagebox.showinfo("Done", f"{count} files organized.")

def undo():
    if not os.path.exists(HISTORY_FILE):
        return

    with open(HISTORY_FILE, "r") as f:
        moved = json.load(f)

    restored = 0
    for item in moved:
        try:
            if os.path.exists(item["from"]):
                shutil.move(item["from"], item["to"])
                restored += 1
        except:
            pass

    log("↩ Undo complete")
    messagebox.showinfo("Undo", f"{restored} files restored.")

def clear_logs():
    textbox.delete("1.0", "end")

# =====================================================
# LIVE RELOAD UI
# =====================================================
def rebuild_ui():
    global textbox, folder_label

    logs = ""
    w = 1200
    h = 760

    try:
        logs = textbox.get("1.0", "end")
        w = app.winfo_width()
        h = app.winfo_height()
    except:
        pass

    for widget in app.winfo_children():
        widget.destroy()

    ctk.set_appearance_mode(SETTINGS["mode"])
    ctk.set_default_color_theme(SETTINGS["theme"])

    build_layout()

    app.geometry(f"{w}x{h}")

    if selected_folder:
        folder_label.configure(text=selected_folder)

    textbox.insert("1.0", logs)

# =====================================================
# PREFERENCES
# =====================================================
def open_preferences():
    win = ctk.CTkToplevel(app)
    win.title("Preferences")
    win.geometry("460x520")
    win.grab_set()

    ctk.CTkLabel(
        win,
        text="Preferences",
        font=("Segoe UI", 26, "bold")
    ).pack(pady=18)

    # ---------------- Appearance Mode
    frm1 = ctk.CTkFrame(win)
    frm1.pack(fill="x", padx=18, pady=8)

    ctk.CTkLabel(frm1, text="Theme Style",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=12, pady=(10,4))

    def change_style(choice):
        if choice == "Dark":
            SETTINGS["mode"] = "dark"
            SETTINGS["glass"] = "normal"

        elif choice == "Light":
            SETTINGS["mode"] = "light"
            SETTINGS["glass"] = "normal"

        elif choice == "Frosted Dark":
            SETTINGS["mode"] = "dark"
            SETTINGS["glass"] = "frosted_dark"

        else:
            SETTINGS["mode"] = "light"
            SETTINGS["glass"] = "frosted_light"

        save_settings()
        rebuild_ui()

    menu1 = ctk.CTkOptionMenu(
        frm1,
        values=["Dark", "Light", "Frosted Dark", "Frosted Light"],
        command=change_style
    )
    menu1.pack(fill="x", padx=12, pady=(0,10))

    # ---------------- Accent
    frm2 = ctk.CTkFrame(win)
    frm2.pack(fill="x", padx=18, pady=8)

    ctk.CTkLabel(frm2, text="Accent Color",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=12, pady=(10,4))

    def change_color(choice):
        SETTINGS["theme"] = choice
        save_settings()
        rebuild_ui()

    menu2 = ctk.CTkOptionMenu(
        frm2,
        values=["blue", "green", "dark-blue"],
        command=change_color
    )
    menu2.set(SETTINGS["theme"])
    menu2.pack(fill="x", padx=12, pady=(0,10))

    # ---------------- Rules
    frm3 = ctk.CTkFrame(win)
    frm3.pack(fill="x", padx=18, pady=8)

    ctk.CTkLabel(frm3, text="Files & Folders",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=12, pady=(10,8))

    ctk.CTkButton(
        frm3,
        text="Custom File Rules",
        command=open_custom_rules
    ).pack(fill="x", padx=12, pady=(0,12))

    ctk.CTkButton(win, text="Close", command=win.destroy).pack(pady=18)

# =====================================================
# RULES WINDOW
# =====================================================
def open_custom_rules():
    win = ctk.CTkToplevel(app)
    win.title("Custom File Rules")
    win.geometry("600x520")
    win.grab_set()

    ctk.CTkLabel(
        win,
        text="Custom File Rules",
        font=("Segoe UI", 24, "bold")
    ).pack(pady=14)

    rulebox = ctk.CTkTextbox(win, height=220, font=("Consolas", 14))
    rulebox.pack(fill="both", expand=True, padx=18, pady=10)

    def refresh():
        rulebox.delete("1.0", "end")
        if not CUSTOM_RULES:
            rulebox.insert("end", "No custom rules.\n")
        else:
            for ext, folder in CUSTOM_RULES.items():
                rulebox.insert("end", f"{ext} → {folder}\n")

    refresh()

    frm = ctk.CTkFrame(win)
    frm.pack(fill="x", padx=18, pady=10)

    ext = ctk.CTkEntry(frm, placeholder_text="Extension (.apk, .psd, .)")
    ext.grid(row=0, column=0, padx=6, pady=10, sticky="ew")

    folder = ctk.CTkEntry(frm, placeholder_text="Folder Name")
    folder.grid(row=0, column=1, padx=6, pady=10, sticky="ew")

    frm.grid_columnconfigure((0,1), weight=1)

    def add_rule():
        e = ext.get().strip().lower()
        f = folder.get().strip()

        if not e.startswith("."):
            e = "." + e

        if e and f:
            CUSTOM_RULES[e] = f
            save_rules()
            refresh()

    def delete_rule():
        e = ext.get().strip().lower()

        if not e.startswith("."):
            e = "." + e

        if e in CUSTOM_RULES:
            del CUSTOM_RULES[e]
            save_rules()
            refresh()

    btn = ctk.CTkFrame(win, fg_color="transparent")
    btn.pack(pady=10)

    ctk.CTkButton(btn, text="Add Rule",
                  command=add_rule).grid(row=0, column=0, padx=6)

    ctk.CTkButton(btn, text="Delete Rule",
                  command=delete_rule).grid(row=0, column=1, padx=6)

    ctk.CTkButton(btn, text="Close",
                  command=win.destroy).grid(row=0, column=2, padx=6)

# =====================================================
# MAIN UI
# =====================================================
def build_layout():
    global textbox, folder_label

    colors = get_colors()

    app.attributes("-alpha", colors["window_alpha"])

    app.grid_columnconfigure(0, weight=1)
    app.grid_rowconfigure(2, weight=1)

    # Header
    header = ctk.CTkFrame(
        app,
        corner_radius=28,
        fg_color=colors["header"],
        border_width=1,
        border_color=colors["border"]
    )
    header.grid(row=0, column=0, padx=18, pady=(18,10), sticky="ew")
    header.grid_columnconfigure(0, weight=1)

    ctk.CTkLabel(
        header,
        text="📁 Dklutter",
        font=("Segoe UI", 30, "bold")
    ).grid(row=0, column=0, padx=20, pady=20, sticky="w")

    ctk.CTkButton(
        header,
        text="⚙ Preferences",
        width=150,
        command=open_preferences
    ).grid(row=0, column=1, padx=15)

    # Toolbar
    toolbar = ctk.CTkFrame(
        app,
        corner_radius=28,
        fg_color=colors["toolbar"],
        border_width=1,
        border_color=colors["border"]
    )
    toolbar.grid(row=1, column=0, padx=18, pady=(0,10), sticky="ew")

    for i in range(5):
        toolbar.grid_columnconfigure(i, weight=1)

    folder_label = ctk.CTkLabel(toolbar, text="No folder selected", anchor="w")
    folder_label.grid(row=0, column=0, padx=10, pady=15, sticky="ew")

    btn = {"height": 40}

    ctk.CTkButton(toolbar, text="Select Folder",
                  command=choose_folder, **btn).grid(row=0, column=1, padx=5, pady=10, sticky="ew")

    ctk.CTkButton(toolbar, text="Organize",
                  command=organize, **btn).grid(row=0, column=2, padx=5, pady=10, sticky="ew")

    ctk.CTkButton(toolbar, text="Undo",
                  command=undo, **btn).grid(row=0, column=3, padx=5, pady=10, sticky="ew")

    ctk.CTkButton(toolbar, text="Clear Logs",
                  command=clear_logs, **btn).grid(row=0, column=4, padx=5, pady=10, sticky="ew")

    # Logs
    textbox = ctk.CTkTextbox(
        app,
        corner_radius=30,
        fg_color=colors["textbox"],
        border_width=1,
        border_color=colors["border"],
        font=("Consolas", 14)
    )
    textbox.grid(row=2, column=0, padx=18, pady=10, sticky="nsew")

    # Footer
    ctk.CTkLabel(
        app,
        text="DKlutter 0.1_EXE",
        text_color=colors["footer"]
    ).grid(row=3, column=0, pady=(0,10))

# =====================================================
# START
# =====================================================
ctk.set_appearance_mode(SETTINGS["mode"])
ctk.set_default_color_theme(SETTINGS["theme"])

app = ctk.CTk()
app.title("Dklutter-File Organizer")
app.geometry("1200x760")
app.minsize(900, 600)

build_layout()
app.mainloop()