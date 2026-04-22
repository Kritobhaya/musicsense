import os
import subprocess
import json
import acoustid
import mutagen
import pyaudiowpatch as pyaudio
import wave
from io import BytesIO
from typing import Dict, Optional, Tuple, List

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FPCALC_PATH = os.path.join(BASE_DIR, "bin", "fpcalc.exe")

class AudioEngine:
    def __init__(self):
        # Configure acoustid to use our local fpcalc
        if os.path.exists(FPCALC_PATH):
            os.environ["FPCALC"] = FPCALC_PATH
            print(f"SonicVault: Using local fpcalc at {FPCALC_PATH}")
        else:
            print("SonicVault: Local fpcalc NOT found. Fingerprinting may fail.")

    def fingerprint_file(self, file_path: str) -> Tuple[Optional[str], float]:
        """
        Generates a Chromaprint fingerprint and duration for a file.
        Returns: (fingerprint_string, duration)
        """
        try:
            duration, fingerprint = acoustid.fingerprint_file(file_path)
            return fingerprint, duration
        except Exception as e:
            print(f"Error fingerprinting {file_path}: {e}")
            return None, 0.0

    def get_file_quality(self, file_path: str) -> Dict:
        """
        Extracts technical quality metrics from an audio file.
        """
        try:
            audio = mutagen.File(file_path)
            if audio is None:
                return {"error": "Could not read file metadata"}
            
            info = audio.info
            return {
                "bitrate": getattr(info, 'bitrate', 0) // 1000,  # kbps
                "sample_rate": getattr(info, 'sample_rate', 0),    # Hz
                "channels": getattr(info, 'channels', 0),
                "format": os.path.splitext(file_path)[1].lower().replace('.', ''),
                "bits_per_sample": getattr(info, 'bits_per_sample', 0) # Only for some formats like FLAC
            }
        except Exception as e:
            return {"error": str(e)}

    def identify_fingerprint(self, fingerprint: str, duration: float, api_key: str = "HrcaVgAs1T") -> Optional[Dict]:
        """
        Looks up a fingerprint in the AcoustID database.
        Default API key is the 'pyacoustid' demonstration key.
        """
        try:
            response = acoustid.lookup(api_key, fingerprint, duration)
            results = acoustid.parse_lookup_result(response)
            
            # Get the best match based on score
            best_match = None
            highest_score = 0
            
            for score, recording_id, title, artist in results:
                if score > highest_score:
                    highest_score = score
                    best_match = {
                        "title": title,
                        "artist": artist,
                        "score": score,
                        "id": recording_id
                    }
            return best_match
        except Exception as e:
            print(f"AcoustID lookup err: {e}")
            return None

    def capture_system_audio(self, duration: int = 10) -> Optional[BytesIO]:
        """
        Captures audio from the default WASAPI loopback device.
        Requires PyAudioWPatch.
        """
        try:
            with pyaudio.PyAudio() as p:
                wasapi_info = p.get_host_api_info_by_type(pyaudio.paWASAPI)
                default_speakers = p.get_device_info_by_index(wasapi_info["defaultOutputDevice"])
                
                if not default_speakers["isLoopbackDevice"]:
                    for loopback in p.get_loopback_device_info_generator():
                        if default_speakers["name"] in loopback["name"]:
                            default_speakers = loopback
                            break
                
                print(f"SonicVault: Capturing from {default_speakers['name']}")
                
                stream = p.open(format=pyaudio.paInt16,
                                channels=default_speakers["maxInputChannels"],
                                rate=int(default_speakers["defaultSampleRate"]),
                                input=True,
                                input_device_index=default_speakers["index"])

                frames = []
                # Calculate number of chunks
                chunk = 1024
                num_chunks = int(default_speakers["defaultSampleRate"] / chunk * duration)
                
                print(f"SonicVault: Capture started for {duration} seconds...")
                try:
                    for i in range(0, num_chunks):
                        data = stream.read(chunk, exception_on_overflow=False)
                        frames.append(data)
                except Exception as e:
                    print(f"SonicVault: Capture interrupted: {e}")
                
                print("SonicVault: Capture finished.")
                
                stream.stop_stream()
                stream.close()

                # Convert to WAV in memory
                buffer = BytesIO()
                with wave.open(buffer, 'wb') as wf:
                    wf.setnchannels(default_speakers["maxInputChannels"])
                    wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
                    wf.setframerate(int(default_speakers["defaultSampleRate"]))
                    wf.writeframes(b''.join(frames))
                
                buffer.seek(0)
                return buffer
        except Exception as e:
            print(f"Capture error: {e}")
            return None

# Simple test block
if __name__ == "__main__":
    engine = AudioEngine()
    # test with a file if provided
    import sys
    if len(sys.argv) > 1:
        f, d = engine.fingerprint_file(sys.argv[1])
        print(f"Fingerprint: {f[:20]}...")
        print(f"Duration: {d}")
        quality = engine.get_file_quality(sys.argv[1])
        print(f"Quality: {quality}")
        match = engine.identify_fingerprint(f, d)
        print(f"Match: {match}")
