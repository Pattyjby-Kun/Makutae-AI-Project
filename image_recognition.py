# image_recognition.py
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import torch

def identify_image(image_path):
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # ✅ โหลด processor และ model ใหม่ทุกครั้ง (กัน cache)
    processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
    model = CLIPModel.from_pretrained(
        "openai/clip-vit-base-patch32",
        use_safetensors=True,     # ✅โหลดไฟล์ .safetensors แทน .bin
        ignore_mismatched_sizes=True
    ).to(device)

    # ✅ โหลดภาพใหม่ทุกครั้ง (บังคับไม่ให้ cache)
    image = Image.open(image_path).convert("RGB").copy()

    labels = [
        "Mona Lisa",
        "Eiffel Tower",
        "Big Ben",
        "Statue of Liberty",
        "Taj Mahal",
        "Great Wall of China",
        "Pyramids of Giza",
        "Colosseum",
        "Mount Fuji"
    ]

    inputs = processor(text=labels, images=image, return_tensors="pt", padding=True).to(device)
    outputs = model(**inputs)
    logits_per_image = outputs.logits_per_image
    probs = logits_per_image.softmax(dim=1)
    best_label = labels[probs.argmax()]
    print(f"🧠 AI Prediction: {best_label}")
    return best_label
