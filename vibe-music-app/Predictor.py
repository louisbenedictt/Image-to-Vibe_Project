import json
import os
import numpy as np
from PIL import Image, ImageOps
import tensorflow as tf

IMAGE_SIZE = (160, 160)

def load_model(model_path, class_names_path):
    #For loading a Keras model and sequence of class names from JSON
    model = tf.keras.models.load_model(model_path)
    with open(class_names_path, "r", encoding="utf-8") as f:
        class_names = json.load(f)
    return model, class_names


def _resize_with_crop(image, target_size=IMAGE_SIZE):  #To perform crop and resize to the IMAGE_SIZE.
    rgb_image = ImageOps.exif_transpose(image).convert("RGB")
    target_w, target_h = target_size
    src_w, src_h = rgb_image.size

    if src_w <= 0 or src_h <= 0:
        raise ValueError("Invalid image size.") #raise used for throwing an error or exception intentionally when an invalid condition is met.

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


def prepare_image(image): #Convert a Pillow image into (1, 160, 160, 3) float32.
    fitted = _resize_with_crop(image, IMAGE_SIZE)
    # No need to rescaling since it has been implemented in train_model.py.
    arr = np.asarray(fitted, dtype=np.float32)
    return np.expand_dims(arr, axis=0)


def predict_vibes(model, class_names, image): #Predict the vibe probability and sort it.
    batch = prepare_image(image)
    probs = model.predict(batch, verbose=0)[0]

    result = {}
    for idx, label in enumerate(class_names):
        if idx < len(probs):
            result[str(label)] = round(float(probs[idx]), 4)

    return dict(sorted(result.items(), key=lambda item: item[1], reverse=True))


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    # Check the file location based on repo structure. 
    model_file = os.path.join(base_dir, "models", "vibe_model.keras")
    labels_file = os.path.join(base_dir, "models", "class_names.json")

    if not os.path.exists(model_file):
        model_file = os.path.join(base_dir, "vibe_model.keras")
    if not os.path.exists(labels_file):
        labels_file = os.path.join(base_dir, "class_names.json")

    sample_path = os.path.join(base_dir, "sample.jpg")
    if os.path.exists(model_file) and os.path.exists(labels_file) and os.path.exists(sample_path):
        loaded_model, loaded_classes = load_model(model_file, labels_file)
        with Image.open(sample_path) as img:
            output = predict_vibes(loaded_model, loaded_classes, img)
        print("Prediction:", output)