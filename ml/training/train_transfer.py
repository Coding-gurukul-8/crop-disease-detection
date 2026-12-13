
"""Training entry point for the MobileNetV2 transfer-learning head."""

import json
from pathlib import Path
from datetime import datetime

import tensorflow as tf

from ml.preprocessing.dataset_pipeline import build_datasets
from ml.preprocessing.augmentation import get_augmentation_pipeline
from ml.preprocessing.class_weights import compute_class_weights
from ml.training.transfer_mobilenetv2 import build_mobilenetv2_model


# Training configuration
EPOCHS = 10
BATCH_SIZE = 8
LEARNING_RATE = 1e-3

HISTORY_PATH = Path(__file__).with_name("mobilenetv2_history.json")

# Separate timestamped TensorBoard logs for MobileNetV2.
LOG_DIR = Path("ml/training/logs") / (
    f"transfer_mobilenetv2_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
)

# Separate checkpoint for MobileNetV2.
CHECKPOINT_PATH = Path(
    "ml/models/mobilenetv2_head_checkpoint.keras"
)


def main():
    """Build datasets, train the frozen MobileNetV2 head, and save history."""

    # Build train, validation, and test datasets.
    train_ds, val_ds, test_ds, class_names = build_datasets(
        batch_size=BATCH_SIZE,
        cache_to_disk=True,
    )

    print("Classes:", class_names)

    # Apply augmentation to training data ONLY.
    augmentation = get_augmentation_pipeline()

    train_ds = train_ds.map(
        lambda images, labels: (
            augmentation(images, training=True),
            labels,
        ),
        num_parallel_calls=tf.data.AUTOTUNE,
    )

    # Calculate balanced class weights using dataset class ordering.
    class_weights = compute_class_weights(
        class_names=class_names
    )

    print("Class weights:", class_weights)

    # Build MobileNetV2 with its pretrained base frozen.
    model = build_mobilenetv2_model(
        input_shape=(224, 224, 3),
        num_classes=len(class_names),
    )

    # Compile the classification head.
    model.compile(
        optimizer=tf.keras.optimizers.Adam(
            learning_rate=LEARNING_RATE
        ),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    model.summary()

    # Prepare checkpoint directory.
    CHECKPOINT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Separate TensorBoard, checkpoint, and early-stopping callbacks.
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

    # Train the MobileNetV2 classification head.
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS,
        class_weight=class_weights,
        callbacks=callbacks,
    )

    # Convert history values to Python floats for JSON.
    history_data = {
        key: [float(value) for value in values]
        for key, values in history.history.items()
    }

    # Save MobileNetV2 history separately from baseline history.
    HISTORY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with HISTORY_PATH.open("w", encoding="utf-8") as file:
        json.dump(history_data, file, indent=4)

    # Find the epoch with the highest validation accuracy.
    best_epoch_index = max(
        range(len(history_data["val_accuracy"])),
        key=lambda index: history_data["val_accuracy"][index],
    )

    best_val_accuracy = history_data["val_accuracy"][
        best_epoch_index
    ]

    print(
        f"Best validation accuracy: "
        f"{best_val_accuracy:.4f} "
        f"at epoch {best_epoch_index + 1}"
    )

    print(f"Training history saved to: {HISTORY_PATH}")
    print(f"Best checkpoint saved to: {CHECKPOINT_PATH}")
    print(f"TensorBoard logs saved to: {LOG_DIR}")

    # Test dataset is intentionally not evaluated in this prompt.
    # Test evaluation belongs to a later project prompt.

    # To view logs locally, run:
    # tensorboard --logdir ml/training/logs


if __name__ == "__main__":
    main()

