# api_server.py
from flask import Flask, request, jsonify
from image_recognition import identify_image
from knowledge_fetcher import get_info
from summarizer import summarize_text
from tts_module import speak_text
import base64, os, traceback
from flask_cors import CORS
from urllib.parse import urljoin
import time
import ssl
import tempfile

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})  # ✅ อนุญาตทุกโดเมนเรียก API ได้

def generate_self_signed_cert():
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    import datetime

    # สร้างกุญแจ RSA
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "TH"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Chonburi"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "Bangsaen"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "BUU AI Project"),
        x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
    ])
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.utcnow())
        .not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=365))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost")]), critical=False)
        .sign(key, hashes.SHA256())
    )

    # เขียน cert/key ลงไฟล์ temp
    cert_pem = cert.public_bytes(serialization.Encoding.PEM)
    key_pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption()
    )

    cert_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pem")
    key_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pem")
    cert_file.write(cert_pem)
    key_file.write(key_pem)
    cert_file.close()
    key_file.close()
    return cert_file.name, key_file.name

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

        label = identify_image(image_path)
        info = get_info(label)
        summary = summarize_text(info)
        audio_path = speak_text(summary)

        # ✅ Normalize ทุก path ให้ใช้ forward slash แน่นอน
        image_path = image_path.replace("\\", "/")
        audio_path = audio_path.replace("\\", "/")

        # ✅ ใช้ urljoin เพื่อให้ URL ประกอบถูกทุก OS
        base_url = "https://10.80.93.69:8000/"
        full_audio_url = urljoin(base_url, audio_path)
        full_image_url = urljoin(base_url, image_path)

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
    return jsonify({"status": "ok"})  # ✅ สำหรับเช็กว่าระบบยังรันอยู่ไหม

# ✅ ให้ Flask เปิดทางให้เข้าถึงไฟล์เสียงได้
@app.route('/static/audio/<path:filename>')
def serve_audio(filename):
    from flask import send_from_directory
    return send_from_directory('static/audio', filename)

@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"  # ✅ อนุญาตทุกโดเมน
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Cross-Origin-Resource-Policy"] = "cross-origin"  # ✅ สำคัญมากสำหรับ <audio>
    response.headers["Cross-Origin-Embedder-Policy"] = "unsafe-none"   # ✅ ป้องกันเบราว์เซอร์บล็อกเสียง
    return response


if __name__ == "__main__":
    cert, key = generate_self_signed_cert()
    app.run(host="0.0.0.0", port=8000, debug=True, ssl_context=(cert, key))

