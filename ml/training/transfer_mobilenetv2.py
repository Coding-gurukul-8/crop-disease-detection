"""MobileNetV2 transfer-learning model definition."""

import tensorflow as tf


def build_mobilenetv2_model(
    input_shape=(224, 224, 3),
    num_classes=8,
) -> tf.keras.Model:
    """Build a frozen MobileNetV2 model with a custom classification head."""

    # Load MobileNetV2 with ImageNet pretrained weights.
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet",
    )

    # Freeze the pretrained convolutional base.
    base_model.trainable = False

    inputs = tf.keras.Input(shape=input_shape, name="input_image")

    # Dataset pipeline produces [0, 1] images.
    # MobileNetV2 ImageNet weights expect [-1, 1].
    # Rescale internally to keep the dataset pipeline unchanged.
    x = tf.keras.layers.Rescaling(
        scale=2.0,
        offset=-1.0,
        name="mobilenetv2_input_rescaling",
    )(inputs)

    x = base_model(x, training=False)

    x = tf.keras.layers.GlobalAveragePooling2D(
        name="global_average_pooling"
    )(x)

    x = tf.keras.layers.Dropout(
        0.3,
        name="dropout",
    )(x)

    outputs = tf.keras.layers.Dense(
        num_classes,
        activation="softmax",
        name="predictions",
    )(x)

    model = tf.keras.Model(
        inputs=inputs,
        outputs=outputs,
        name="MobileNetV2_Transfer_Learning",
    )

    return model


if __name__ == "__main__":
    model = build_mobilenetv2_model()

    print("\nMobileNetV2 Model Summary:")
    model.summary()

    print("\nParameter Counts:")
    print(f"Total parameters: {model.count_params():,}")
    print(f"Trainable parameters: {sum(tf.size(w).numpy() for w in model.trainable_weights):,}")
    print(
        "Non-trainable parameters: "
        f"{sum(tf.size(w).numpy() for w in model.non_trainable_weights):,}"
    )