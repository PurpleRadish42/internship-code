import os
import pandas as pd
import shutil
from rich.console import Console
from rich.progress import track

console = Console()

# Step 1: List available Excel files
xlsx_files = [f for f in os.listdir() if f.endswith(".xlsx")]

if not xlsx_files:
    console.print("[red]❌ No .xlsx files found in the current directory![/red]")
    exit()

console.print("[bold cyan]📄 Select an Excel file to process:[/bold cyan]")
for idx, file in enumerate(xlsx_files, 1):
    console.print(f"[green]{idx}.[/green] {file}")

choice = input("\nEnter the number of the file you want to use: ")

try:
    file_index = int(choice) - 1
    if file_index < 0 or file_index >= len(xlsx_files):
        raise ValueError
    EXCEL_FILE = xlsx_files[file_index]
except ValueError:
    console.print("[red]❌ Invalid choice. Exiting.[/red]")
    exit()

# Step 2: Set paths and parameters
IMAGE_FOLDER = "image_output"
DEST_FOLDER = f"grouped_images_{os.path.splitext(EXCEL_FILE)[0]}"
IMAGE_COLUMNS = ["Oral cavity Photos", "Breast Photos", "Releveant images"]

# Step 3: Load data
df = pd.read_excel(EXCEL_FILE)
os.makedirs(DEST_FOLDER, exist_ok=True)

# Step 4: Process and group images
for idx, row in track(df.iterrows(), total=len(df), description="🗂 Grouping images..."):
    village = str(row.get("Village Name", "Unknown")).strip()
    if not village:
        console.print(f"[red]❌ Missing Village Nameat row {idx}[/red]")
        continue

    village_folder = os.path.join(DEST_FOLDER, village)
    os.makedirs(village_folder, exist_ok=True)

    for col in IMAGE_COLUMNS:
        image_entries = str(row.get(col, "")).strip()
        if not image_entries or image_entries.lower() == "nan":
            continue

        image_list = image_entries.strip(";").split(";")

        for img_name in image_list:
            img_name = img_name.strip()
            if not img_name:
                continue

            src_path = os.path.join(IMAGE_FOLDER, img_name)
            dest_path = os.path.join(village_folder, img_name)

            if os.path.exists(src_path):
                shutil.copy2(src_path, dest_path)
                console.print(f"[green]✔ Copied:[/green] {img_name} → [blue]{village}[/blue]")
            else:
                console.print(f"[yellow]⚠ Missing image:[/yellow] {img_name}")

console.print(f"\n[bold green]✅ Done! Grouped images saved in:[/bold green] [cyan]{DEST_FOLDER}[/cyan]")
