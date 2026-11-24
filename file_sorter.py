import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

# Automatically detects the client's Downloads and Desktop folders on Mac OR Windows
default_downloads = os.path.join(os.path.expanduser("~"), "Downloads")
default_desktop = os.path.join(os.path.expanduser("~"), "Desktop")

# File extensions and the folders they sort into
folders = {
    ".mp3": "Audio files",
    ".wav": "Audio files",
    ".mp4": "Video files",
    ".mov": "Video files",
    ".jpg": "Image files",
    ".jpeg": "Image files",
    ".png": "Image files",
    ".html": "HTML files",
    ".css": "CSS files",
    ".dmg": "DMG files",
    ".pdf": "PDF files",
    ".txt": "TXT files",
    ".docx": "Word documents",
    ".xlsx": "Excel spreadsheets",
    ".csv": "CSV files",
    ".zip": "ZIP archives",
}

# --- Build the Client's Visual Window ---
root = tk.Tk()
root.title("Auto File Sorter")
root.geometry("430x520")
root.resizable(False, False)

tk.Label(root, text="1. Choose Folder to Sort:", font=("Arial", 12, "bold")).pack(
    anchor="w", padx=20, pady=(15, 5)
)

selected_path = tk.StringVar(value=default_downloads)

tk.Radiobutton(
    root,
    text="Downloads Folder (Recommended)",
    variable=selected_path,
    value=default_downloads,
).pack(anchor="w", padx=30)

tk.Radiobutton(
    root,
    text="Desktop Folder",
    variable=selected_path,
    value=default_desktop,
).pack(anchor="w", padx=30)


def choose_custom_folder():
    folder = filedialog.askdirectory(title="Select Folder to Sort")
    if folder:
        selected_path.set(folder)
        custom_label.config(text=f"Selected: {folder}")


tk.Button(root, text="Or Pick a Different Folder...", command=choose_custom_folder).pack(
    anchor="w", padx=30, pady=6
)
custom_label = tk.Label(root, text="", fg="gray", wraplength=370)
custom_label.pack(anchor="w", padx=30)

tk.Label(root, text="2. Which File Types Do You Want Sorted?", font=("Arial", 12, "bold")).pack(
    anchor="w", padx=20, pady=(15, 5)
)

# Creates a neat 2-column grid of checkboxes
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
    base_path = selected_path.get()
    if not os.path.exists(base_path):
        messagebox.showerror("Error", f"Could not find folder:\n{base_path}")
        return

    active_categories = {cat for cat, var in category_vars.items() if var.get()}
    if not active_categories:
        messagebox.showwarning("Select a Category", "Please check at least one file type.")
        return

    skip_folders = {name.lower() for name in folders.values()}
    moved_count = 0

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

                    if not os.path.exists(dest_path):
                        shutil.move(src_path, dest_path)
                        moved_count += 1
                    break

    messagebox.showinfo(
        "All Done!", f"Successfully organized {moved_count} files inside:\n{base_path}"
    )


tk.Button(
    root,
    text="Run File Sorter",
    command=run_sorter,
    bg="#2e7d32",
    fg="white",
    font=("Arial", 12, "bold"),
    padx=25,
    pady=10,
).pack(pady=25)

root.mainloop()
