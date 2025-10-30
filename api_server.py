from flask import Flask, request, jsonify, send_from_directory
from image_recognition import identify_image
from knowledge_fetcher import get_info
from summarizer import summarize_text
from tts_module import speak_text
import base64, os, traceback, time
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route("/upload", methods=["POST"])
def upload():
    try:
        data = request.get_json()
        image_data = data["image"].split(",")[1]
        image_bytes = base64.b64decode(image_data)

        os.makedirs("static/uploads", exist_ok=True)
        timestamp = int(time.time())
        image_path = f"static/uploads/captured_{timestamp}.jpg"

        with open(image_path, "wb") as f:
            f.write(image_bytes)

        print(f"📸 Received image: {image_path}")

        label = identify_image(image_path)
        info = get_info(label)
        summary = summarize_text(info)
        audio_path = speak_text(summary)
        print(f"🔊 Generated audio: {audio_path}")

        image_path = image_path.replace("\\", "/")
        audio_path = audio_path.replace("\\", "/")

        base_url = f"{request.scheme}://{request.host}/"
        full_audio_url = os.path.join(base_url, audio_path)
        full_image_url = os.path.join(base_url, image_path)

        return jsonify({
            "label": label,
            "summary": summary,
            "audio": f"{full_audio_url}?t={timestamp}",
            "image_path": f"{full_image_url}?t={timestamp}"
        })

    except Exception as e:
        print("\n🔥 ERROR DETECTED 🔥")
        traceback.print_exc()
        print("-----------------------------------------------------\n")
        return jsonify({"error": str(e)}), 500


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route('/static/audio/<path:filename>')
def serve_audio(filename):
    return send_from_directory('static/audio', filename)

@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Cross-Origin-Resource-Policy"] = "cross-origin"
    response.headers["Cross-Origin-Embedder-Policy"] = "unsafe-none"
    return response

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True, ssl_context=("cert.pem", "key.pem"))
