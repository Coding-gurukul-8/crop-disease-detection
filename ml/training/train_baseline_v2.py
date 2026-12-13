"""Train the regularized baseline CNN v2.

This deliberately reuses the original baseline training logic,
with separate v2 model, history, checkpoint, and log paths.
"""

import json
from pathlib import Path
from datetime import datetime

import tensorflow as tf

from ml.preprocessing.dataset_pipeline import build_datasets
from ml.preprocessing.augmentation import get_augmentation_pipeline
from ml.preprocessing.class_weights import compute_class_weights
from ml.training.baseline_cnn_v2 import build_baseline_cnn_v2


# Training configuration (same as original baseline).
EPOCHS = 15
BATCH_SIZE = 8
LEARNING_RATE = 1e-3

HISTORY_PATH = Path(__file__).with_name("baseline_v2_history.json")

# Separate timestamped TensorBoard logs.
LOG_DIR = Path("ml/training/logs") / (
    f"baseline_v2_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
)

# Separate v2 checkpoint and final model.
CHECKPOINT_PATH = Path("ml/models/baseline_cnn_v2_checkpoint.keras")
MODEL_PATH = Path("ml/models/baseline_cnn_v2.keras")


def main():
    """Build datasets, train v2, and save its history and model."""

    train_ds, val_ds, test_ds, class_names = build_datasets(
        batch_size=BATCH_SIZE,
        cache_to_disk=True,
    )

    print("Classes:", class_names)

    # Augmentation is applied to training data only.
    augmentation = get_augmentation_pipeline()

    train_ds = train_ds.map(
        lambda images, labels: (
            augmentation(images, training=True),
            labels,
        ),
        num_parallel_calls=tf.data.AUTOTUNE,
    )

    # Use the same class-weight calculation as the baseline.
    class_weights = compute_class_weights(
        class_names=class_names
    )

    print("Class weights:", class_weights)

    # Build regularized v2 model.
    model = build_baseline_cnn_v2(
        input_shape=(224, 224, 3),
        num_classes=len(class_names),
    )

    model.compile(
        optimizer=tf.keras.optimizers.Adam(
            learning_rate=LEARNING_RATE
        ),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    model.summary()

    CHECKPOINT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    callbacks = [
        tf.keras.callbacks.TensorBoard(
            log_dir=str(LOG_DIR),
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(CHECKPOINT_PATH),
            monitor="val_accuracy",
            save_best_only=True,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=4,
            restore_best_weights=True,
        ),
    ]

    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS,
        class_weight=class_weights,
        callbacks=callbacks,
    )

    history_data = {
        key: [float(value) for value in values]
        for key, values in history.history.items()
    }

    HISTORY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with HISTORY_PATH.open("w", encoding="utf-8") as file:
        json.dump(history_data, file, indent=4)

    best_epoch_index = max(
        range(len(history_data["val_accuracy"])),
        key=lambda index: history_data["val_accuracy"][index],
    )

    best_val_accuracy = history_data["val_accuracy"][
        best_epoch_index
    ]

    print(
        f"Best v2 validation accuracy: "
        f"{best_val_accuracy:.4f} "
        f"at epoch {best_epoch_index + 1}"
    )

    print(f"Training history saved to: {HISTORY_PATH}")
    print(f"Best checkpoint saved to: {CHECKPOINT_PATH}")
    print(f"TensorBoard logs saved to: {LOG_DIR}")

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    model.save(MODEL_PATH)

    print(f"Final v2 model saved to: {MODEL_PATH}")

    # test_ds is intentionally not evaluated here.
    # Test evaluation is performed separately.


if __name__ == "__main__":
    main()