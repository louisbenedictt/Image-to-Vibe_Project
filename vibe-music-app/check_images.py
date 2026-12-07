import os
from PIL import Image
import imagehash

SOURCE_DIR = "dataset_vibe"
CLEAN_DIR = "dataset_clean"
MIN_SIZE = 224
CATEGORIES = ["nature", "rainy", "party", "sunset"]

# type of file that allowed
ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png")

seen_hashes = set()

for category in CATEGORIES:
    src_folder = os.path.join(SOURCE_DIR, category)
    dst_folder = os.path.join(CLEAN_DIR, category)
    os.makedirs(dst_folder, exist_ok=True)
    
    valid_count = 0
    skipped = 0
    
    for filename in os.listdir(src_folder):
        # 1. Filter file 
        if not filename.lower().endswith(ALLOWED_EXTENSIONS):
            skipped += 1
            continue
            
        filepath = os.path.join(src_folder, filename)
        try:
            # 2. Check file
            with Image.open(filepath) as img:
                img.verify()
                
            # 3. Check resolution, detect duplicate, and standarization
            with Image.open(filepath) as img:
                img = img.convert("RGB")
                if img.width < MIN_SIZE or img.height < MIN_SIZE:
                    continue
                 
                img_hash = str(imagehash.phash(img))
                if img_hash in seen_hashes:
                    continue
                seen_hashes.add(img_hash)
                
                # 4. Save all the file in one format (.jpg)
                new_name = f"{category}_{valid_count:04d}.jpg"
                img.save(os.path.join(dst_folder, new_name), "JPEG", quality=90)
                valid_count += 1
        except Exception:
            continue
            
    print(f"{category}: {valid_count} clean images (skipped because format : {skipped})")