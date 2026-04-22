import os
import sqlite3
from typing import List, Dict, Set
from audio_engine import AudioEngine

class LibraryScanner:
    def __init__(self, db_path: str = "sonicvault.db"):
        self.engine = AudioEngine()
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS files (
                path TEXT PRIMARY KEY,
                fingerprint TEXT,
                acoustid TEXT,
                bitrate INTEGER,
                sample_rate INTEGER,
                format TEXT,
                title TEXT,
                artist TEXT,
                last_scanned TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def scan_directory(self, root_dir: str):
        """
        Recursively scans a directory for audio files and fingerprints them.
        """
        audio_extensions = {'.mp3', '.wav', '.flac', '.m4a', '.ogg', '.wma'}
        exclude_dirs = {'venv', '.git', 'node_modules', '__pycache__', 'bin'}
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            for root, dirs, files in os.walk(root_dir):
                # Don't descend into excluded directories
                dirs[:] = [d for d in dirs if d not in exclude_dirs]
                
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in audio_extensions:
                        file_path = os.path.join(root, file)
                        self._process_file(file_path, cursor)
            conn.commit()
        finally:
            conn.close()

    def _process_file(self, file_path: str, cursor: sqlite3.Cursor):
        print(f"SonicVault: Processing {os.path.basename(file_path)}...")
        
        # Check if already scanned to avoid redundant work
        cursor.execute('SELECT path FROM files WHERE path = ?', (file_path,))
        if cursor.fetchone():
            return

        # 1. Fingerprint
        fingerprint, duration = self.engine.fingerprint_file(file_path)
        if not fingerprint:
            return

        # 2. Quality & Metadata
        quality = self.engine.get_file_quality(file_path)
        
        # Try to extract artist/title from mutagen tags
        artist = None
        title = None
        try:
            import mutagen
            audio = mutagen.File(file_path)
            if audio:
                if 'artist' in audio: artist = str(audio['artist'][0])
                elif 'TPE1' in audio: artist = str(audio['TPE1'][0]) # ID3
                
                if 'title' in audio: title = str(audio['title'][0])
                elif 'TIT2' in audio: title = str(audio['TIT2'][0]) # ID3
        except Exception as e:
            print(f"SonicVault: Tag extraction failed for {file_path}: {e}")

        # 3. Insert
        cursor.execute('''
            INSERT OR REPLACE INTO files (path, fingerprint, bitrate, sample_rate, format, artist, title)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (file_path, fingerprint, quality.get('bitrate'), quality.get('sample_rate'), quality.get('format'), artist, title))

    def find_duplicates(self) -> List[Dict]:
        """
        Groups files by fingerprint and returns groups with more than one file.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Find fingerprints that appear more than once
        cursor.execute('''
            SELECT fingerprint FROM files 
            GROUP BY fingerprint 
            HAVING COUNT(fingerprint) > 1
        ''')
        duplicate_fps = [row['fingerprint'] for row in cursor.fetchall()]
        
        duplicate_groups = []
        for fp in duplicate_fps:
            cursor.execute('SELECT * FROM files WHERE fingerprint = ?', (fp,))
            group = [dict(row) for row in cursor.fetchall()]
            duplicate_groups.append({
                "fingerprint": fp,
                "files": group
            })
            
        conn.close()
        return duplicate_groups

if __name__ == "__main__":
    scanner = LibraryScanner()
    import sys
    if len(sys.argv) > 1:
        scanner.scan_directory(sys.argv[1])
        dupes = scanner.find_duplicates()
        print(f"Found {len(dupes)} duplicate groups.")
        for group in dupes:
            print(f"Group: {len(group['files'])} files")
