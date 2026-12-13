"""Regularized CNN baseline v2 for comparison with the original baseline."""

import tensorflow as tf


def build_baseline_cnn_v2(
    input_shape=(224, 224, 3),
    num_classes=8,
) -> tf.keras.Model:
    """Build a CNN with Dropout and L2 kernel regularization."""

    l2 = tf.keras.regularizers.l2(1e-4)

    model = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=input_shape),

            # Convolutional block 1
            tf.keras.layers.Conv2D(
                32,
                (3, 3),
                activation="relu",
                padding="same",
                kernel_regularizer=l2,
            ),
            tf.keras.layers.MaxPooling2D((2, 2)),

            # Convolutional block 2
            tf.keras.layers.Conv2D(
                64,
                (3, 3),
                activation="relu",
                padding="same",
                kernel_regularizer=l2,
            ),
            tf.keras.layers.MaxPooling2D((2, 2)),

            # Convolutional block 3
            tf.keras.layers.Conv2D(
                128,
                (3, 3),
                activation="relu",
                padding="same",
                kernel_regularizer=l2,
            ),
            tf.keras.layers.MaxPooling2D((2, 2)),

            tf.keras.layers.GlobalAveragePooling2D(),

            tf.keras.layers.Dense(
                128,
                activation="relu",
                kernel_regularizer=l2,
            ),

            tf.keras.layers.Dropout(0.4),

            tf.keras.layers.Dense(
                num_classes,
                activation="softmax",
                kernel_regularizer=l2,
            ),
        ],
        name="baseline_cnn_v2",
    )

    return model


if __name__ == "__main__":
    model = build_baseline_cnn_v2()
    model.summary()