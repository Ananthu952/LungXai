import numpy as np
import tensorflow as tf
import cv2
from tensorflow.keras.models import load_model

IMG_SIZE = (224, 224)

class_names = [
    "Bacterial Pneumonia",
    "Corona Virus Disease",
    "Normal",
    "Tuberculosis",
    "Viral Pneumonia"
]

# ---------------------------------------------------
# Load Model
# ---------------------------------------------------
def load_trained_model():
    model = load_model("model/lung_model.h5")
    return model


# ---------------------------------------------------
# Preprocess Image
# ---------------------------------------------------
def preprocess_image(file_bytes):
    nparr = np.frombuffer(file_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    img = cv2.resize(img, IMG_SIZE)

    img_array = np.expand_dims(img, axis=0)
    img_array = img_array.astype("float32") / 255.0

    return img, img_array


# ---------------------------------------------------
# Grad-CAM++ (SAFE for nested MobileNet)
# ---------------------------------------------------
def generate_gradcam(model, img_array, predicted_class):

    # Find MobileNet base model
    base_model = None
    for layer in model.layers:
        if "mobilenet" in layer.name.lower():
            base_model = layer
            break

    if base_model is None:
        raise ValueError("MobileNet base model not found.")

    # Get last convolution layer inside MobileNetV2
    last_conv_layer = base_model.get_layer("Conv_1")

    # Model only for convolution output
    conv_model = tf.keras.models.Model(
        inputs=base_model.input,
        outputs=last_conv_layer.output
    )

    # Forward pass through base model
    conv_outputs = conv_model(img_array)

    with tf.GradientTape() as tape:
        tape.watch(conv_outputs)

        # Manually pass through classifier layers
        x = conv_outputs
        for layer in model.layers[1:]:
            x = layer(x)

        predictions = x
        loss = predictions[:, predicted_class]

    grads = tape.gradient(loss, conv_outputs)

    # Grad-CAM++ weighting
    first = grads
    second = grads ** 2
    third = grads ** 3

    global_sum = tf.reduce_sum(conv_outputs, axis=(1, 2), keepdims=True)

    alpha_num = second
    alpha_denom = 2 * second + third * global_sum
    alpha_denom = tf.where(alpha_denom != 0.0, alpha_denom, tf.ones_like(alpha_denom))

    alphas = alpha_num / alpha_denom

    weights = tf.reduce_sum(alphas * tf.nn.relu(first), axis=(1, 2))

    cam = tf.reduce_sum(weights[:, tf.newaxis, tf.newaxis, :] * conv_outputs, axis=-1)

    heatmap = tf.maximum(cam[0], 0)
    heatmap /= tf.reduce_max(heatmap) + 1e-8

    return heatmap.numpy()


# ---------------------------------------------------
# Overlay Heatmap
# ---------------------------------------------------
def overlay_heatmap(original_img, heatmap):

    heatmap = cv2.resize(
        heatmap,
        (original_img.shape[1], original_img.shape[0])
    )

    heatmap = np.uint8(255 * heatmap)
    heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

    superimposed_img = cv2.addWeighted(
        original_img,
        0.6,
        heatmap,
        0.4,
        0
    )

    return superimposed_img