# img_down.py
import os
import subprocess
import sys
from colorama import Fore, Style, init
import glob
import zipfile
import shutil

init(autoreset=True)

def list_excel_files():
    files = glob.glob("*.xlsx")
    return [f for f in files if not f.endswith("_WITH_IMG.xlsx")]

def choose_file(files):
    print(Fore.CYAN + "\n📁 Available Excel files:")
    for idx, file in enumerate(files):
        print(Fore.YELLOW + f"[{idx + 1}] {file}")
    
    while True:
        try:
            choice = int(input(Fore.GREEN + "\n👉 Enter the number of the file to process: "))
            if 1 <= choice <= len(files):
                return files[choice - 1]
        except ValueError:
            pass
        print(Fore.RED + "Invalid selection. Try again.")

def run_r_script(input_file, output_file, folder_name="image_output"):
    try:
        subprocess.run(
            ["Rscript", "r_image_down.R", input_file, output_file, folder_name],
            check=True
        )
        print(Fore.GREEN + f"\n✅ Success! Saved updated file as: {output_file}")
    except subprocess.CalledProcessError:
        print(Fore.RED + "\n❌ Error executing R script.")
        sys.exit(1)

def zip_images_into_output(input_filename, folder_path):
    base_name = os.path.splitext(os.path.basename(input_filename))[0]
    zip_filename = os.path.join(folder_path, f"{base_name}.zip")

    print(Fore.CYAN + f"\n📦 Zipping images to: {zip_filename}")
    
    with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                file_path = os.path.join(root, file)
                # Skip the zip file itself
                if file_path == zip_filename:
                    continue
                arcname = os.path.relpath(file_path, start=folder_path)
                zipf.write(file_path, arcname)

    print(Fore.YELLOW + f"🧹 Deleting individual image files from: {folder_path}")
    
    # Now delete all image files except the zip
    for file in os.listdir(folder_path):
        file_path = os.path.join(folder_path, file)
        if file_path != zip_filename and file.lower().endswith((".jpg", ".jpeg", ".png")):
            os.remove(file_path)

    print(Fore.GREEN + f"✅ Done! Only the zip file remains in {folder_path}")

def main():
    files = list_excel_files()
    if not files:
        print(Fore.RED + "❌ No Excel files found.")
        return

    chosen_file = choose_file(files)
    print(Fore.CYAN + f"\n📂 Processing: {chosen_file}...")

    base_name = os.path.splitext(chosen_file)[0]
    output_file = f"{base_name}_WITH_IMG.xlsx"
    image_folder = "image_output"

    run_r_script(chosen_file, output_file)

    # Zip images inside the output folder using the input file name
    if os.path.exists(image_folder):
        zip_images_into_output(chosen_file, image_folder)

if __name__ == "__main__":
    main()