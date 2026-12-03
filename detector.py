
import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForImageClassification

MODEL_NAME = "dima806/deepfake_vs_real_image_detection"

processor = None
model = None


def load_model():
    global processor, model

    if model is None:
        print("Loading DeepFake detection model...")

        processor = AutoImageProcessor.from_pretrained(MODEL_NAME)
        model = AutoModelForImageClassification.from_pretrained(MODEL_NAME)

        model.eval()
        print("Model loaded successfully!")

    return processor, model


def analyze_image(image):
    processor, model = load_model()

    inputs = processor(images=image, return_tensors="pt")

    with torch.no_grad():
        outputs = model(**inputs)
        probabilities = torch.softmax(outputs.logits, dim=1)[0]

    scores = {
        model.config.id2label[i]: float(probabilities[i])
        for i in range(len(probabilities))
    }

    predicted_label = max(scores, key=scores.get)

    return {
        "prediction": predicted_label,
        "confidence": scores[predicted_label],
        "scores": scores
    }
