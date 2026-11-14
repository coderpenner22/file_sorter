import os
import shutil
from dotenv import load_dotenv

load_dotenv(override=True)
raw_paths = os.environ.get("TARGET_PATHS")

if not raw_paths:
    raise ValueError("TARGET_PATHS not found. Check your .env file.")

target_folders = [p.strip() for p in raw_paths.split(",") if p.strip()]

folders = {
    ".mp3": "Audio files",
    ".mp4": "Video files",
    #images
    ".jpg": "Image files",
    ".png": "Image files",
    ".html": "HTML files",
    ".css": "CSS files",
    ".dmg": "DMG files",
    ".pdf": "PDF files",
    ".txt": "TXT files",
}

# Folder names to skip so we don't re-sort already sorted folders or hidden system folders
skip_folders = {name.lower() for name in folders.values()}

for base_path in target_folders:
    if not os.path.exists(base_path):
        print(f"Skipping missing folder: {base_path}")
        continue

    # os.walk automatically visits base_path AND every subfolder inside it
    for current_root, dirs, files in os.walk(base_path):
        # Skip hidden folders (starting with '.') and already-sorted category folders
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in skip_folders]

        for file in files:
            if file.startswith("."):
                continue

            for ext, folder_name in folders.items():
                if file.lower().endswith(ext):
                    dest_folder = os.path.join(current_root, folder_name)
                    if not os.path.exists(dest_folder):
                        os.makedirs(dest_folder)

                    src_path = os.path.join(current_root, file)
                    dest_path = os.path.join(dest_folder, file)

                    if not os.path.exists(dest_path):
                        shutil.move(src_path, dest_path)
                    break

    print(f"Finished scanning and sorting all subfolders in: {base_path}")
