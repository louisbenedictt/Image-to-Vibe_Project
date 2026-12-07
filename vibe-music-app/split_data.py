import os
import random
import shutil # copy file photo to the new folder

# Automatically follows the location of the split_data.py file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLEAN_DIR = os.path.join(BASE_DIR, "dataset_clean")
FINAL_DIR = os.path.join(BASE_DIR, "dataset_final")

CATEGORIES = ["nature", "party", "rainy", "sunset"]
SEED = 42
random.seed(SEED)

for category in CATEGORIES:
    src_folder = os.path.join(CLEAN_DIR, category)
    files = [f for f in os.listdir(src_folder) if os.path.isfile(os.path.join(src_folder, f))]
    random.shuffle(files)

    total = len(files)
    train_end = int(total * 0.70)
    val_end = train_end + int(total * 0.15)

    splits = {
        "train": files[:train_end],
        "val": files[train_end:val_end],
        "test": files[val_end:]
    }

    for split_name, split_files in splits.items():
        target_folder = os.path.join(FINAL_DIR, split_name, category)
        os.makedirs(target_folder, exist_ok=True)
        for f in split_files:
            shutil.copy2(os.path.join(src_folder, f), os.path.join(target_folder, f))

    print(f"{category} (Total {total}) -> Train: {len(splits['train'])}, Val: {len(splits['val'])}, Test: {len(splits['test'])}")