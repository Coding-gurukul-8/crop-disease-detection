# Baseline CNN: Overfitting and Underfitting Analysis

# 

# \## Training Curves

# 

# The baseline CNN was trained for 15 epochs. The training and validation curves show consistent improvement during most of the training process.

# 

- [Baseline accuracy curves](baseline_accuracy.png)

- [Baseline loss curves](baseline_loss.png)

# 

# \## Observed Training Behaviour

# 

# The model learned effectively during the first 13 epochs:

# 

# \- Training accuracy increased from 26.21% at epoch 1 to 87.49% at epoch 13.

# \- Validation accuracy reached its best value of 90.72% at epoch 13.

# \- Training loss decreased from 1.875 to 0.331.

# \- Validation loss reached its minimum of 0.316 at epoch 13.

# 

# After epoch 13, mild late-stage overfitting became visible:

# 

# \- Training accuracy increased from 87.49% at epoch 13 to 90.78% at epoch 15.

# \- Training loss decreased from 0.331 to 0.272.

# \- Validation accuracy decreased slightly from 90.72% to 89.70%.

# \- Validation loss increased from 0.316 to 0.365.

# 

# This divergence suggests mild overfitting after approximately epoch 13. However, the validation accuracy remains high and close to training accuracy, so the baseline does not show severe overfitting. There is no evidence of significant underfitting because both training and validation accuracy improved substantially.

# 

# \## Test Set Evaluation

# 

# The Prompt 31 evaluation on the independent test dataset produced:

# 

# \- Test accuracy: 89.49%

# \- Test loss: 0.289

# 

# The final epoch's validation accuracy was 89.70%, giving a difference of approximately 0.21 percentage points from test accuracy. Compared with the best validation accuracy of 90.72% at epoch 13, the difference is approximately 1.23 percentage points.

# 

# These results indicate that validation performance is reasonably representative of test performance, with no large validation-to-test accuracy gap.

# 

# \## Conclusion and Recommendation

# 

# The baseline CNN demonstrates strong learning performance with mild late-stage overfitting beginning after approximately epoch 13. Significant underfitting is not observed.

# 

# A regularized model variant using dropout and/or L2 regularization is recommended for Prompt 33. The purpose is to determine whether regularization can reduce the late-stage divergence between training and validation performance and improve generalization. The original baseline model and its evaluation artifacts should remain unchanged.

