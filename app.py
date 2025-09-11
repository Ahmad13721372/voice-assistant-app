from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import os
from gtts import gTTS
from faster_whisper import WhisperModel
import soundfile as sf

app = FastAPI()

# Mount frontend folder
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

# Load Whisper model (tiny = کم‌مصرف و سریع‌تر برای پلن Free)
model = WhisperModel("tiny", device="cpu", compute_type="int8")

@app.get("/")
async def index():
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    temp_path = "temp_audio.wav"
    with open(temp_path, "wb") as f:
        f.write(await file.read())
    audio, _ = sf.read(temp_path)
    segments, _ = model.transcribe(audio, beam_size=5)
    text = " ".join([seg.text for seg in segments])
    os.remove(temp_path)
    return {"transcription": text}

@app.post("/speak")
async def speak(text: str):
    output_path = "frontend/output.mp3"
    tts = gTTS(text=text, lang="fa")
    tts.save(output_path)
    return {"audio_url": "/frontend/output.mp3"}
