from flask import Flask, request, jsonify
from image_recognition import identify_image
from knowledge_fetcher import get_info
from summarizer import summarize_text
from tts_module import speak_text
import base64, os
from flask_cors import CORS


app = Flask(__name__)
CORS(app)  # ✅ เปิดให้ PHP เรียกข้ามโดเมนได้

@app.route("/upload", methods=["POST"])
def upload():
    data = request.get_json()
    image_data = data["image"].split(",")[1]
    image_bytes = base64.b64decode(image_data)

    os.makedirs("static/uploads", exist_ok=True)
    image_path = "static/uploads/captured.jpg"
    with open(image_path, "wb") as f:
        f.write(image_bytes)

    # วิเคราะห์ภาพ
    label = identify_image(image_path)
    info = get_info(label)
    summary = summarize_text(info)
    audio_path = speak_text(summary)

    return jsonify({
        "label": label,
        "summary": summary,
        "audio": "/" + audio_path,
        "image_path": "/" + image_path
    })

if __name__ == "__main__":
    app.run(port=8000, debug=True)
