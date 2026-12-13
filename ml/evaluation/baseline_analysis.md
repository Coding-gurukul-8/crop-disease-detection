# \# Baseline CNN Analysis

# 

# \## Original Baseline Conclusion and Recommendation

# 

# The original baseline CNN demonstrates strong learning performance with mild late-stage overfitting beginning after approximately epoch 13. Significant underfitting is not observed.

# 

# The original model achieved:

# \- Best training accuracy: 90.78%

# \- Best validation accuracy: 90.72%

# \- Final validation accuracy: 89.70%

# \- Best validation loss: 0.316

# \- Final validation loss: 0.365

# \- Test accuracy: 89.49%

# \- Test loss: 0.289

# 

# A regularized model variant using Dropout and L2 regularization was evaluated in Prompt 33 to determine whether regularization could reduce late-stage divergence and improve generalization. The original baseline model and its evaluation artifacts remain unchanged.

# 

# \## Prompt 33 — Regularized Baseline V2 Comparison

# 

# The regularized CNN v2 uses L2 kernel regularization (1e-4) in its convolutional and dense layers, together with Dropout (0.4) after the hidden dense layer.

# 

# The v2 model was trained using the same dataset pipeline, augmentation, class weights, optimizer, learning rate, batch size, and early-stopping configuration as the original baseline.

# 

# \### Training and Validation Comparison

# 

# | Metric | Original Baseline | Regularized V2 |

# |---|---:|---:|

# | Best training accuracy | 90.78% | 76.25% |

# | Best validation accuracy | 90.72% | 75.16% |

# | Final validation accuracy | 89.70% | 66.18% |

# | Best validation loss | 0.316 | 0.707 |

# | Final validation loss | 0.365 | 1.026 |

# 

# The original model's best training-validation accuracy gap was approximately 0.06 percentage points. V2's corresponding gap was approximately 1.09 percentage points.

# 

# Although V2 had a slightly larger accuracy gap at its best validation epoch, its final validation accuracy decreased by 8.98 percentage points from its best value, while validation loss increased from 0.707 to 1.026. This indicates substantial late-stage deterioration in validation performance.

# 

# \### Held-Out Test Set Comparison

# 

# | Metric | Original Baseline | Regularized V2 |

# |---|---:|---:|

# | Test accuracy | 89.49% | 74.31% |

# | Test loss | 0.289 | 0.683 |

# 

# V2 test accuracy decreased by 15.18 percentage points compared with the original baseline. Test loss also increased from 0.289 to 0.683.

# 

# \### Conclusion

# 

# The regularized V2 model did not improve generalization or overall performance. It did not measurably reduce the overfitting problem in a useful way: despite a relatively small accuracy gap at its best validation epoch, validation performance deteriorated substantially toward the end of training.

# 

# The original baseline CNN remains the stronger model, achieving 89.49% test accuracy compared with 74.31% for V2. Therefore, the original baseline is retained as the better-performing model. The V2 model and its separate evaluation artifacts are preserved for comparison; the original baseline model and results were not overwritten.

