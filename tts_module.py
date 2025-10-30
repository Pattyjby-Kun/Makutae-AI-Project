# tts_module.py
from gtts import gTTS
import os
import time

def speak_text(text):
    try:
        # ✅ สร้างโฟลเดอร์เสียง
        os.makedirs("static/audio", exist_ok=True)

        # ✅ ตั้งชื่อไฟล์ไม่ซ้ำกัน
        filename = f"speech_{int(time.time())}.mp3"

        # ✅ ใช้ forward slash ตั้งแต่ต้น
        path = f"static/audio/{filename}"

        # ✅ สร้างเสียงด้วย gTTS
        tts = gTTS(text=text, lang="en")
        tts.save(path)

        print(f"✅ Saved TTS file: {path}")
        return path  # <-- จะเป็น static/audio/... เท่านั้น
    except Exception as e:
        print("❌ [TTS ERROR]:", e)
        return None
