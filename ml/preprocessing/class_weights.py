
"""
Class weight computation module.

Computes balanced class weights from the training dataset
to handle class imbalance in crop disease detection.
"""

from pathlib import Path
from typing import Dict, List, Optional
import warnings

import numpy as np
from sklearn.utils.class_weight import compute_class_weight


# Supported image formats used in the project dataset.
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

# Warn when a class weight becomes unusually high.
SUSPICIOUS_WEIGHT_THRESHOLD = 10.0


def compute_class_weights(
    train_ds_dir: str = "ml/dataset/split/train",
    class_names: Optional[List[str]] = None,
) -> Dict[int, float]:
    """
    Compute balanced class weights using training image counts.

    Args:
        train_ds_dir: Directory containing one folder per class.
        class_names: Class names in the same alphabetical order
            used by image_dataset_from_directory().

    Returns:
        Dictionary containing integer class indices as keys
        and positive floating-point class weights as values.

    Raises:
        FileNotFoundError: If the training directory does not exist.
        ValueError: If the dataset does not contain exactly eight
            valid class folders or class ordering is incorrect.
    """

    train_path = Path(train_ds_dir)

    if not train_path.is_dir():
        raise FileNotFoundError(
            f"Training directory not found: {train_path.resolve()}"
        )

    # image_dataset_from_directory() uses alphabetical folder order
    # by default. Keep exactly the same ordering to prevent
    # class-index and prediction-label mismatches.
    actual_class_names = sorted(
        folder.name
        for folder in train_path.iterdir()
        if folder.is_dir()
    )

    if len(actual_class_names) != 8:
        raise ValueError(
            f"Expected exactly 8 class folders, "
            f"but found {len(actual_class_names)}: "
            f"{actual_class_names}"
        )

    if class_names is None:
        class_names = actual_class_names
    else:
        class_names = list(class_names)

        if class_names != actual_class_names:
            raise ValueError(
                "Class ordering mismatch!\n"
                f"Expected: {actual_class_names}\n"
                f"Received: {class_names}"
            )

    # Count images directly from the training folder structure.
    class_counts = []

    for class_name in class_names:
        class_dir = train_path / class_name

        image_count = sum(
            1
            for image_path in class_dir.rglob("*")
            if image_path.is_file()
            and image_path.suffix.lower() in IMAGE_EXTENSIONS
        )

        if image_count == 0:
            raise ValueError(
                f"No supported images found in class: {class_name}"
            )

        class_counts.append(image_count)

    # Generate integer labels corresponding to alphabetical
    # class indices, consistent with the training dataset.
    y = np.concatenate(
        [
            np.full(count, index, dtype=np.int64)
            for index, count in enumerate(class_counts)
        ]
    )

    classes = np.arange(len(class_names), dtype=np.int64)

    # Calculate balanced class weights using scikit-learn.
    weights = compute_class_weight(
        class_weight="balanced",
        classes=classes,
        y=y,
    )

    # Return weights using integer class indices.
    class_weight_dict = {
        int(index): float(weight)
        for index, weight in zip(classes, weights)
    }

    # Print class name, image count, and calculated weight.
    print("\nBalanced Class Weights")
    print("=" * 70)

    for index, (class_name, image_count) in enumerate(
        zip(class_names, class_counts)
    ):
        weight = class_weight_dict[index]

        print(
            f"Class {index}: {class_name} | "
            f"Images: {image_count} | "
            f"Weight: {weight:.4f}"
        )

    print("=" * 70)
    print(f"Total images: {sum(class_counts)}")
    print(f"Total classes: {len(class_names)}")

    # Warn if class imbalance is severe.
    if max(class_weight_dict.values()) > SUSPICIOUS_WEIGHT_THRESHOLD:
        warnings.warn(
            "A class weight exceeds 10.0. "
            "Class imbalance may be severe. Consider investigating "
            "oversampling as an additional mitigation.",
            RuntimeWarning,
            stacklevel=2,
        )

    return class_weight_dict
