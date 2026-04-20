from fastapi import FastAPI, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from scanner import LibraryScanner
from audio_engine import AudioEngine
from typing import List, Dict
import os

app = FastAPI(title="SonicVault API")

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

scanner = LibraryScanner()
engine = AudioEngine()

@app.get("/")
def read_root():
    return {"message": "SonicVault API is running"}

@app.post("/scan")
def start_scan(path: str, background_tasks: BackgroundTasks):
    if not os.path.exists(path):
        return {"error": "Path does not exist"}
    
    background_tasks.add_task(scanner.scan_directory, path)
    return {"status": "scanning", "path": path}

@app.get("/duplicates")
def get_duplicates():
    return scanner.find_duplicates()

@app.get("/identify-live")
def identify_live(duration: int = 10):
    """
    Captures system audio and identifies it.
    """
    buffer = engine.capture_system_audio(duration)
    if not buffer:
        return {"error": "Could not capture audio"}
    
    # Save temp file for acoustid
    temp_path = "temp_capture.wav"
    with open(temp_path, "wb") as f:
        f.write(buffer.read())
    
    fingerprint, d = engine.fingerprint_file(temp_path)
    if not fingerprint:
        return {"error": "Could not fingerprint capture"}
    
    match = engine.identify_fingerprint(fingerprint, d)
    return {
        "status": "success",
        "match": match,
        "duration": d
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)
