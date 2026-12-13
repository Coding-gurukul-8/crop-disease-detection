
"""Evaluate the baseline CNN on the held-out test dataset."""

import json
from datetime import datetime, timezone
from pathlib import Path

import tensorflow as tf

from ml.preprocessing.dataset_pipeline import build_datasets


BATCH_SIZE = 8
MODEL_PATH = Path("ml/models/baseline_cnn.keras")
RESULTS_PATH = Path("ml/evaluation/baseline_results.json")


def main():
    """Evaluate the saved baseline model on test data only."""

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Baseline model not found: {MODEL_PATH}"
        )

    # Build datasets using the established project pipeline.
    _, _, test_ds, class_names = build_datasets(
        batch_size=BATCH_SIZE,
        cache_to_disk=True,
    )

    print("Classes:", class_names)
    print("Loading baseline model:", MODEL_PATH)

    model = tf.keras.models.load_model(MODEL_PATH)

    # Evaluate exclusively on the held-out test dataset.
    metrics = model.evaluate(
        test_ds,
        return_dict=True,
        verbose=1,
    )

    results = {
        "loss": float(metrics["loss"]),
        "accuracy": float(metrics["accuracy"]),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model_file": str(MODEL_PATH).replace("\\", "/"),
    }

    RESULTS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print(
        f"Baseline CNN — Test Accuracy: "
        f"{results['accuracy']:.1%}, "
        f"Test Loss: {results['loss']:.3f}"
    )

    print(f"Test results saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
