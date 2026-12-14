import json
import os
import numpy as np
from PIL import Image, ImageOps
import tensorflow as tf

IMAGE_SIZE = (160, 160)

def load_model(model_path, class_names_path):
    """Load a Keras model and a sequence of class names from JSON."""
    model = tf.keras.models.load_model(model_path)
    with open(class_names_path, "r", encoding="utf-8") as f:
        class_names = json.load(f)
    return model, class_names


def _resize_with_crop(image, target_size=IMAGE_SIZE):
    """Perform a center-crop according to the aspect ratio, then resize to the target dimensions."""
    rgb_image = ImageOps.exif_transpose(image).convert("RGB")
    target_w, target_h = target_size
    src_w, src_h = rgb_image.size

    if src_w <= 0 or src_h <= 0:
        raise ValueError("Invalid image size.")

    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        crop_w = int(round(src_h * target_ratio))
        left = (src_w - crop_w) // 2
        cropped = rgb_image.crop((left, 0, left + crop_w, src_h))
    elif src_ratio < target_ratio:
        crop_h = int(round(src_w / target_ratio))
        top = (src_h - crop_h) // 2
        cropped = rgb_image.crop((0, top, src_w, top + crop_h))
    else:
        cropped = rgb_image

    return cropped.resize(target_size, Image.Resampling.BILINEAR)


def prepare_image(image):
    """Convert a Pillow image into (1, 160, 160, 3) float32."""
    fitted = _resize_with_crop(image, IMAGE_SIZE)
    # Rescaling (-1..1) has been implemented within the P4 model, so keep the 0-255 scale.
    arr = np.asarray(fitted, dtype=np.float32)
    return np.expand_dims(arr, axis=0)


def predict_vibes(model, class_names, image):
    """Predict the vibe probability from scale 0.0 – 1.0 and sorting it from highest to lowest"""
    batch = prepare_image(image)
    probs = model.predict(batch, verbose=0)[0]

    result = {}
    for idx, label in enumerate(class_names):
        if idx < len(probs):
            result[str(label)] = round(float(probs[idx]), 4)

    return dict(sorted(result.items(), key=lambda item: item[1], reverse=True))


# Photo test below written with help from Claude (Anthropic), reviewed by the team.
if __name__ == "__main__":
    import sys

    base_dir = os.path.dirname(os.path.abspath(__file__))
    # Look for the model in models/ first, then in this folder
    model_file = os.path.join(base_dir, "models", "vibe_model.keras")
    labels_file = os.path.join(base_dir, "models", "class_names.json")

    if not os.path.exists(model_file):
        model_file = os.path.join(base_dir, "vibe_model.keras")
    if not os.path.exists(labels_file):
        labels_file = os.path.join(base_dir, "class_names.json")

    if not os.path.exists(model_file) or not os.path.exists(labels_file):
        print("vibe_model.keras / class_names.json not found. Run train_model.py first.")
        sys.exit(1)

    loaded_model, loaded_classes = load_model(model_file, labels_file)   # load once

    def test_photo(photo_path):
        """Predict one photo and print the result."""
        photo_path = photo_path.strip().strip('"')     # allow "Copy as path" quotes
        if not os.path.isfile(photo_path):
            print(f"Photo not found: {photo_path}")
            return
        try:
            with Image.open(photo_path) as img:
                output = predict_vibes(loaded_model, loaded_classes, img)
        except Exception as error:
            print(f"Could not read {photo_path}: {error}")
            return
        top_vibe = next(iter(output))
        print(f"\n{os.path.basename(photo_path)} -> {top_vibe.capitalize()}")
        for vibe, score in output.items():            # scores are 0..1, show them as %
            print(f"  {vibe:<7} {score:6.1%}")

    if len(sys.argv) > 1:
        # e.g. python Predictor.py photo1.jpg photo2.jpg
        for path in sys.argv[1:]:
            test_photo(path)
    else:
        # no photo given: keep asking until an empty line
        print("Paste a photo path and press Enter (empty line to quit).")
        while True:
            path = input("Photo: ")
            if path.strip() == "":
                break
            test_photo(path)
