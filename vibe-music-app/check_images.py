import os
import imagehash #Image library in Python for detecting duplicate photos, even when the files and their sizes differ
from PIL import Image #Image processing libraries in Python

base_path = os.path.dirname(os.path.abspath(__file__))
source_file = os.path.join(base_path,"dataset_vibe")
clean_file = os.path.join(base_path,"dataset_clean")
#minimum width and height for the photo (224 times 224 pixels)
min_size = 224

# This is the category of vibes that we will use 
categories = ["nature", "party", "rainy", "sunset"]
# This is the format that allowed for transfer learning 
extensions = (".jpg", ".jpeg", ".png")
# Put in set
seen_file = set()

for category in categories :
    # It will join the path from the source_file then the category(nature,rain,party,sunset)
    src_folder = os.path.join(source_file,category)
    # It will join the path from the clean_file then the category(nature,rain,party,sunset)
    result_folder = os.path.join(clean_file,category)
    # Created nested folder structured based on path
    os.makedirs(result_folder,exist_ok=True)
    count = 0
    skipped = 0

    for filename in os.listdir(src_folder):
        # Filter the file
        file = filename.lower()
        if not file.endswith(extensions):
            skipped += 1
            continue

        filepath = os.path.join(src_folder,filename)
        if not os.path.isfile(filepath) or os.path.getsize(filepath) == 0:
            continue

        # Check the file
        open_file= Image.open(filepath)
        open_file.verify()
        open_file.close()

        # Check the resolution
        open_image=Image.open(filepath)
        image = open_image.convert("RGB")
        open_image.close()

        if image.width < min_size or image.height < min_size :
            continue

        # Converting them into a text-based format, so that the program can detect and remove duplicate images during the data cleaning process.
        image_hash = str(imagehash.phash(image))
        if image_hash in seen_file :
            continue
        seen_file.add(image_hash)

        new_name = f"{category}_{count:04d}.jpg"
        image.save(os.path.join(result_folder, new_name), "JPEG", quality=90)
        count += 1

    print(f"{category}: {count} clean images (skipped because format : {skipped})")
        