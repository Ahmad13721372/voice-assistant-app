from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import os
from gtts import gTTS
from faster_whisper import WhisperModel
import soundfile as sf

app = FastAPI()

app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

model = WhisperModel("small", device="cpu", compute_type="int8")

@app.get("/")
async def index():
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    audio_file = file.filename
    with open(audio_file, "wb") as f:
        f.write(await file.read())
    audio, sr = sf.read(audio_file)
    segments, _ = model.transcribe(audio, beam_size=5)
    text = " \".join([seg.text for seg in segments])
    os.remove(audio_file)
    return {"transcription": text}

@app.post("/speak")
async def speak(text: str):
    tts = gTTS(text=text, lang="fa")
    tts.save("output.mp3")
    return {"audio_url": "/frontend/output.mp3"}
