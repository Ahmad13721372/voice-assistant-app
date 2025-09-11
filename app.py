from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
import speech_recognition as sr
from gtts import gTTS
import io
import uvicorn

app = FastAPI()

@app.get("/")
async def home():
    html_content = open("frontend/index.html", "r", encoding="utf-8").read()
    return HTMLResponse(html_content)

@app.websocket("/ws/audio")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    recognizer = sr.Recognizer()

    while True:
        try:
            # دریافت صدا از مرورگر
            audio_bytes = await websocket.receive_bytes()

            # تبدیل به AudioFile برای recognizer
            with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
                audio_data = recognizer.record(source)
                text = recognizer.recognize_google(audio_data, language="fa-IR")

            print(f"[STT] کاربر گفت: {text}")

            # پاسخ ساده (اینجا می‌توان اتصال به مدل هوش مصنوعی اضافه کرد)
            response_text = f"شما گفتید: {text}"

            # تبدیل متن به صدا
            tts = gTTS(response_text, lang="fa")
            audio_buf = io.BytesIO()
            tts.write_to_fp(audio_buf)
            audio_buf.seek(0)

            # ارسال پاسخ صوتی به مرورگر
            await websocket.send_bytes(audio_buf.read())

        except Exception as e:
            await websocket.send_text(f"[خطا] {e}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
