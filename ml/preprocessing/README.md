# Image Preprocessing Module

This module provides image loading, preprocessing, TensorFlow dataset pipeline construction, training-only data augmentation, and class imbalance handling for the Crop Disease Detection project.

## Pipeline Overview

The preprocessing workflow consists of the following steps:

1. **Load:** Load images from file paths or raw image bytes using `loader.py`, or load directory-based datasets using `dataset_pipeline.py`.
2. **Convert to RGB:** The standalone image loader converts grayscale, RGBA, and other image modes to RGB.
3. **Resize:** Images are resized to 224×224 pixels.
4. **Normalize:** Pixel values are converted to `float32` and normalized to the `[0,1]` range.
5. **Augment:** Apply the augmentation pipeline to training images only.
6. **Batch:** TensorFlow directory-based datasets are batched using the configured batch size.
7. **Cache:** Validation and test datasets are cached after normalization. Training data is not cached.
8. **Prefetch:** All datasets use `tf.data.AUTOTUNE` for efficient batch preparation.

**Important:** `loader.py` and `dataset_pipeline.py` are separate preprocessing paths. The standalone loader uses PIL bilinear resizing, while the TensorFlow dataset pipeline uses `image_dataset_from_directory()` for image loading and resizing.

## Image Size and Normalization

### Image Size

The default input size is 224×224×3 (height, width, RGB channels).

This input shape is used by the project's baseline CNN and MobileNetV2 models.

### Normalization

Both preprocessing paths normalize image pixels to `[0,1]` by dividing by 255.

The TensorFlow dataset pipeline uses:

```python
tf.keras.layers.Rescaling(1.0 / 255)
```

### MobileNetV2 Input Scaling

The dataset pipeline remains normalized to `[0,1]`.

MobileNetV2 pretrained ImageNet weights expect input values in `[-1,1]`. Therefore, the MobileNetV2 model applies an internal rescaling layer:

```python
tf.keras.layers.Rescaling(
    scale=2.0,
    offset=-1.0,
)
```

This keeps the shared dataset pipeline unchanged while providing the expected input range to MobileNetV2.

## Data Augmentation

The augmentation pipeline is implemented in `augmentation.py` using Keras preprocessing layers.

It includes:

- Random rotation
- Random horizontal flipping
- Random zoom
- Random translation
- Random brightness adjustment

Augmentation is applied only to the training dataset.

Validation and test datasets are never augmented, ensuring consistent model evaluation.

Example:

```python
augmentation = get_augmentation_pipeline()

train_ds = train_ds.map(
    lambda images, labels: (
        augmentation(images, training=True),
        labels,
    ),
    num_parallel_calls=tf.data.AUTOTUNE,
)
```

## Dataset Pipeline

The `build_datasets()` function in `dataset_pipeline.py` creates three datasets:

- Training dataset
- Validation dataset
- Test dataset

Example:

```python
from ml.preprocessing.dataset_pipeline import build_datasets

train_ds, val_ds, test_ds, class_names = build_datasets(
    batch_size=32,
    cache_to_disk=False,
)
```

### Dataset Features

- Eight-class validation and class-order consistency checks.
- Categorical labels.
- Image normalization to `[0,1]`.
- Configurable batch size.
- Training dataset shuffling with a fixed seed.
- Validation and test datasets without shuffling.
- Validation and test caching.
- Prefetching using `tf.data.AUTOTUNE`.

The `cache_to_disk` option allows validation and test datasets to use temporary disk-based caching when memory is limited.

Training data is intentionally not cached so that augmentation can produce fresh variations during training.

## Class Imbalance Handling

The project contains eight disease and healthy-leaf categories with different image counts.

The `class_weights.py` module computes balanced class weights using scikit-learn's `compute_class_weight()`.

Example:

```python
from ml.preprocessing.class_weights import compute_class_weights

class_weights = compute_class_weights(
    class_names=class_names
)
```

The function:

- Counts supported image files in each training class.
- Uses alphabetical class ordering consistent with TensorFlow dataset loading.
- Validates that exactly eight class folders exist.
- Checks supplied class ordering.
- Returns integer class indices with positive floating-point weights.
- Warns when a class weight exceeds 10.0.

These weights are passed to model training to help address class imbalance.

## Dataset Statistics

The dataset used for MobileNetV2 head training contained:

| Dataset Split | Images |
|---|---:|
| Training | 6,388 |
| Validation | 1,369 |
| Testing | 1,370 |
| Total | 9,127 |

The dataset contains eight classes.

## Module Files

| File | Description |
|---|---|
| `loader.py` | Loads images from file paths or raw bytes, converts them to RGB, resizes them, and normalizes pixel values. |
| `augmentation.py` | Provides the training-only Keras augmentation pipeline. |
| `dataset_pipeline.py` | Builds, normalizes, batches, caches, and prefetches train, validation, and test datasets. |
| `class_weights.py` | Calculates balanced class weights from training image counts. |
| `test_loader.py` | Tests image loader output shape, data type, pixel range, and error handling. |

## Model Training Integration

The preprocessing module is integrated with the project's training scripts.

### Baseline CNN

The baseline CNN uses the shared dataset pipeline, training-only augmentation, and class weights.

### MobileNetV2 Transfer Learning

The MobileNetV2 training pipeline uses:

- `build_datasets()` for dataset creation.
- `get_augmentation_pipeline()` for training-only augmentation.
- `compute_class_weights()` for class imbalance handling.
- `build_mobilenetv2_model()` for the frozen pretrained model and classification head.

The MobileNetV2 base remains frozen during head training.

The head-training configuration uses Adam with a learning rate of `1e-3` and trains for up to 10 epochs.

## Tests

Run the image loader tests from the repository root:

```bash
pytest ml/preprocessing/test_loader.py -v
```

The tests verify image loading, output shape, data type, normalized pixel range, corrupted-image handling, and equivalence between file-path and raw-byte inputs.

## Production Inference Considerations

The production backend's `preprocessing_service.py` must reproduce the image-loading and preprocessing behavior expected by the selected trained model.

Production inference must maintain:

- RGB image conversion.
- 224×224 image resizing.
- Consistent pixel normalization.
- Correct model-specific input scaling.

Training-only augmentation, caching, and batching must not be applied during production inference.

For MobileNetV2, the model's internal rescaling layer converts `[0,1]` inputs to `[-1,1]`.

## Maintenance

Keep this README synchronized with the implementation and requirements from Prompts 16, 17, 20, 24, 34, and 35.