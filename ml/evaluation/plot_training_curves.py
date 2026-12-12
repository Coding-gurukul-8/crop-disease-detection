
"""Plot training and validation accuracy and loss curves."""

import json
from pathlib import Path

import matplotlib.pyplot as plt


def plot_curves(
    history_json_path: str,
    output_prefix: str,
) -> None:
    """Generate and save accuracy and loss plots from training history."""

    history_path = Path(history_json_path)
    output_path = Path(output_prefix)

    if not history_path.is_file():
        raise FileNotFoundError(
            f"Training history not found: {history_path}"
        )

    with history_path.open("r", encoding="utf-8") as file:
        history = json.load(file)

    required_keys = [
        "accuracy",
        "val_accuracy",
        "loss",
        "val_loss",
    ]

    missing_keys = [
        key for key in required_keys if key not in history
    ]

    if missing_keys:
        raise ValueError(
            f"Missing history keys: {missing_keys}"
        )

    lengths = [len(history[key]) for key in required_keys]

    if not lengths[0] or len(set(lengths)) != 1:
        raise ValueError(
            "All history metrics must have the same non-zero length."
        )

    epochs = range(1, lengths[0] + 1)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Accuracy plot.
    plt.figure(figsize=(9, 6))
    plt.plot(
        epochs,
        history["accuracy"],
        label="Training Accuracy",
    )
    plt.plot(
        epochs,
        history["val_accuracy"],
        label="Validation Accuracy",
    )
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.title("Training and Validation Accuracy")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(
        f"{output_prefix}_accuracy.png",
        dpi=150,
    )
    plt.close()

    # Loss plot.
    plt.figure(figsize=(9, 6))
    plt.plot(
        epochs,
        history["loss"],
        label="Training Loss",
    )
    plt.plot(
        epochs,
        history["val_loss"],
        label="Validation Loss",
    )
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.title("Training and Validation Loss")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(
        f"{output_prefix}_loss.png",
        dpi=150,
    )
    plt.close()

    print("Training curves generated successfully.")
    print(f"Accuracy plot: {output_prefix}_accuracy.png")
    print(f"Loss plot: {output_prefix}_loss.png")
