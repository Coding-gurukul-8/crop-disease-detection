
"""Training entry point for the baseline CNN."""

import json
from pathlib import Path
from datetime import datetime

import tensorflow as tf

from ml.preprocessing.dataset_pipeline import build_datasets
from ml.preprocessing.augmentation import get_augmentation_pipeline
from ml.preprocessing.class_weights import compute_class_weights
from ml.training.baseline_cnn import build_baseline_cnn


# Training configuration
EPOCHS = 15
BATCH_SIZE = 8
LEARNING_RATE = 1e-3

HISTORY_PATH = Path(__file__).with_name("baseline_history.json")

# Timestamped TensorBoard logs prevent previous runs from being overwritten.
LOG_DIR = Path("ml/training/logs") / (
    f"baseline_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
)

# Save the best checkpoint according to validation accuracy.
CHECKPOINT_PATH = Path("ml/models/baseline_cnn_checkpoint.keras")
# Save the final baseline model.
MODEL_PATH = Path("ml/models/baseline_cnn.keras")


def main():
    """Build datasets, compile, train, and save training history."""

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

    # Calculate balanced class weights using the exact
    # class ordering returned by the dataset pipeline.
    class_weights = compute_class_weights(
        class_names=class_names
    )

    print("Class weights:", class_weights)

    # Build the baseline CNN.
    model = build_baseline_cnn(
        input_shape=(224, 224, 3),
        num_classes=len(class_names),
    )

    # Compile the model.
    model.compile(
        optimizer=tf.keras.optimizers.Adam(
            learning_rate=LEARNING_RATE
        ),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    model.summary()

    # Prepare the checkpoint directory.
    CHECKPOINT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # TensorBoard, best-checkpoint, and early-stopping callbacks.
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

    # Train the model.
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS,
        class_weight=class_weights,
        callbacks=callbacks,
    )

    # Convert history values to ordinary Python floats
    # so they can be serialized as JSON.
    history_data = {
        key: [float(value) for value in values]
        for key, values in history.history.items()
    }

    # Save training history.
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
    # Save the final model with the best restored weights.
    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    model.save(MODEL_PATH)

    print(f"Final baseline model saved to: {MODEL_PATH}")

    # To view training logs locally, run:
    # tensorboard --logdir ml/training/logs

    # test_ds is intentionally not evaluated here.
    # Test evaluation belongs to a later project prompt.


if __name__ == "__main__":
    main()
