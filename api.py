from fastapi import FastAPI, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from scanner import LibraryScanner
from audio_engine import AudioEngine
from typing import List, Dict
import os
from recommender import RecommendationEngine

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
recommender = RecommendationEngine()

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

@app.get("/recommendations")
def get_recommendations(limit: int = 6):
    return recommender.get_recommendations(limit)

@app.get("/identify-live")
def identify_live(duration: int = 10):
    """
    Captures system audio and identifies it.
    """
    print(f"SonicVault: Identity request received (duration={duration}s)")
    buffer = engine.capture_system_audio(duration)
    if not buffer:
        print("SonicVault: Capture failed.")
        return {"error": "Could not capture audio"}
    
    # Save temp file for acoustid
    temp_path = "temp_capture.wav"
    try:
        print("SonicVault: Saving capture to disk...")
        with open(temp_path, "wb") as f:
            f.write(buffer.read())
        
        print("SonicVault: Generating fingerprint...")
        fingerprint, d = engine.fingerprint_file(temp_path)
        if not fingerprint:
            return {"error": "Could not fingerprint capture"}
        
        print("SonicVault: Querying AcoustID...")
        match = engine.identify_fingerprint(fingerprint, d)
        
        if match:
            print(f"SonicVault: Match found! {match['title']} by {match['artist']}")
        else:
            print("SonicVault: No match found.")
            
        return {
            "status": "success",
            "match": match,
            "duration": d
        }
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                print("SonicVault: Temp file cleaned up.")
            except:
                pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)
