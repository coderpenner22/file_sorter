import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

home_dir = os.path.expanduser("~")

# Standard directories on Mac and Windows
detected_dirs = {
    "Downloads": os.path.join(home_dir, "Downloads"),
    "Desktop": os.path.join(home_dir, "Desktop"),
    "Documents": os.path.join(home_dir, "Documents"),
}

# Auto-detect Google Drive for Desktop if installed on Mac or Windows
possible_gdrive_paths = [
    os.path.join(home_dir, "Google Drive"),
    os.path.join(home_dir, "My Drive"),
    os.path.join(home_dir, "Library", "CloudStorage"),  # Modern macOS Google Drive location
    "G:\\My Drive",  # Standard Windows Google Drive letter
]

for path in possible_gdrive_paths:
    if os.path.exists(path):
        if path.endswith("CloudStorage"):
            # Find the GoogleDrive-* folder inside macOS CloudStorage
            for item in os.listdir(path):
                if item.startswith("GoogleDrive"):
                    detected_dirs["Google Drive"] = os.path.join(path, item)
                    break
        else:
            detected_dirs["Google Drive"] = path
        break

# File extensions and the folders they sort into
folders = {
    ".mp3": "Audio files",
    ".wav": "Audio files",
    ".m4a": "Audio files",
    ".mp4": "Video files",
    ".mov": "Video files",
    ".jpg": "Image files",
    ".jpeg": "Image files",
    ".png": "Image files",
    ".heic": "Image files",
    ".webp": "Image files",
    ".gif": "Image files",
    ".html": "HTML files",
    ".css": "CSS files",
    ".dmg": "DMG files",
    ".pkg": "Installers",
    ".exe": "Installers",
    ".pdf": "PDF files",
    ".txt": "TXT files",
    ".docx": "Word documents",
    ".doc": "Word documents",
    ".xlsx": "Excel spreadsheets",
    ".xls": "Excel spreadsheets",
    ".csv": "CSV files",
    ".pptx": "Presentations",
    ".zip": "ZIP archives",
    ".rar": "ZIP archives",
    ".7z": "ZIP archives",
}

# --- Build the Client's Visual Window ---
root = tk.Tk()
root.title("Auto File Sorter")
root.geometry("470x670")
root.resizable(False, False)

# Section 1: Multi-Directory Selection
tk.Label(root, text="1. Choose Directories to Sort:", font=("Arial", 12, "bold")).pack(
    anchor="w", padx=20, pady=(15, 5)
)

dir_frame = tk.Frame(root)
dir_frame.pack(anchor="w", padx=30)

dir_vars = {}  # Maps folder path -> BooleanVar

for label, path in detected_dirs.items():
    # Pre-check Downloads and Desktop by default; leave Documents & Google Drive optional
    default_checked = label in ("Downloads", "Desktop")
    var = tk.BooleanVar(value=default_checked)
    dir_vars[path] = var
    tk.Checkbutton(dir_frame, text=f"{label}", variable=var).pack(anchor="w", pady=1)


def add_custom_folder():
    folder = filedialog.askdirectory(title="Add Another Folder to Sort")
    if folder and folder not in dir_vars:
        var = tk.BooleanVar(value=True)
        dir_vars[folder] = var
        folder_name = os.path.basename(folder) or folder
        tk.Checkbutton(dir_frame, text=f"Custom: {folder_name}", variable=var).pack(
            anchor="w", pady=1
        )


tk.Button(root, text="+ Add Another Folder...", command=add_custom_folder).pack(
    anchor="w", padx=30, pady=6
)

# Section 2: File Category Selection
tk.Label(root, text="2. Which File Types Do You Want Sorted?", font=("Arial", 12, "bold")).pack(
    anchor="w", padx=20, pady=(15, 5)
)

checkbox_frame = tk.Frame(root)
checkbox_frame.pack(anchor="w", padx=30)

categories = sorted(set(folders.values()))
category_vars = {}
for index, cat in enumerate(categories):
    var = tk.BooleanVar(value=True)
    category_vars[cat] = var
    row = index // 2
    col = index % 2
    tk.Checkbutton(checkbox_frame, text=cat, variable=var).grid(
        row=row, column=col, sticky="w", padx=(0, 20), pady=2
    )


def run_sorter():
    selected_paths = [path for path, var in dir_vars.items() if var.get()]
    if not selected_paths:
        messagebox.showwarning("No Folder Selected", "Please check at least one directory to sort.")
        return

    active_categories = {cat for cat, var in category_vars.items() if var.get()}
    if not active_categories:
        messagebox.showwarning("Select a Category", "Please check at least one file type.")
        return

    skip_folders = {name.lower() for name in folders.values()}
    moved_count = 0
    sorted_dirs_count = 0

    for base_path in selected_paths:
        if not os.path.exists(base_path):
            continue

        sorted_dirs_count += 1
        for current_root, dirs, files in os.walk(base_path):
            dirs[:] = [
                d for d in dirs if not d.startswith(".") and d.lower() not in skip_folders
            ]

            for file in files:
                if file.startswith("."):
                    continue

                for ext, folder_name in folders.items():
                    if file.lower().endswith(ext) and folder_name in active_categories:
                        dest_folder = os.path.join(current_root, folder_name)
                        if not os.path.exists(dest_folder):
                            os.makedirs(dest_folder)

                        src_path = os.path.join(current_root, file)
                        dest_path = os.path.join(dest_folder, file)

                        # Auto-rename duplicate files instead of skipping them
                        base_name, extension = os.path.splitext(file)
                        counter = 1
                        while os.path.exists(dest_path):
                            dest_path = os.path.join(
                                dest_folder, f"{base_name} ({counter}){extension}"
                            )
                            counter += 1

                        shutil.move(src_path, dest_path)
                        moved_count += 1
                        break

    messagebox.showinfo(
        "All Done!",
        f"Successfully organized {moved_count} files across {sorted_dirs_count} directories!",
    )


# Mac + Windows compatible solid green button
run_btn = tk.Label(
    root,
    text="Run File Sorter",
    bg="#2e7d32",
    fg="white",
    font=("Arial", 13, "bold"),
    padx=30,
    pady=12,
    cursor="pointinghand",
)
run_btn.pack(pady=25)
run_btn.bind("<Button-1>", lambda e: run_sorter())
run_btn.bind("<Enter>", lambda e: run_btn.config(bg="#1b5e20"))
run_btn.bind("<Leave>", lambda e: run_btn.config(bg="#2e7d32"))

root.mainloop()
