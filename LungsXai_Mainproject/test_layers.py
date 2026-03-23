from utils.gradcam import load_trained_model

model = load_trained_model()

print("MODEL SUMMARY:\n")
model.summary()

print("\nLAST 15 LAYERS:\n")
for layer in model.layers[-15:]:
    print(layer.name, "-", layer.__class__.__name__)