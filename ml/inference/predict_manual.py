
"""Manual image prediction using the trained MobileNetV2 model."""

from pathlib import Path
import sys

import numpy as np
import tensorflow as tf

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "ml" / "models" / "mobilenetv2_head_checkpoint.keras"

CLASS_NAMES = [
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___healthy",
]


def predict_image(image_path):
    """Predict the disease class of a leaf image."""

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(f"Image not found: {image_path}")

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    model = tf.keras.models.load_model(MODEL_PATH)

    image = tf.keras.utils.load_img(
        image_path,
        target_size=(224, 224),
        color_mode="rgb",
    )

    image_array = tf.keras.utils.img_to_array(image)
    image_array = image_array / 255.0
    image_array = np.expand_dims(image_array, axis=0)

    probabilities = model.predict(image_array, verbose=0)[0]

    predicted_index = int(np.argmax(probabilities))
    predicted_class = CLASS_NAMES[predicted_index]
    confidence = float(probabilities[predicted_index]) * 100

    print("\n========== MANUAL PREDICTION ==========")
    print(f"Image: {image_path.name}")
    print(f"Predicted class: {predicted_class}")
    print(f"Confidence: {confidence:.2f}%")
    print("\nAll class probabilities:")

    for index, probability in enumerate(probabilities):
        print(
            f"{CLASS_NAMES[index]}: "
            f"{probability * 100:.2f}%"
        )

    print("=======================================")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(
            'Usage: python ml\\inference\\predict_manual.py "IMAGE_PATH"'
        )
        sys.exit(1)

    predict_image(sys.argv[1])
