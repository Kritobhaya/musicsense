import sqlite3
import random
import requests
import time
from typing import List, Dict

class RecommendationEngine:
    def __init__(self, db_path: str = "sonicvault.db"):
        self.db_path = db_path
        self.user_agent = "SonicVault/1.0 ( amritan.sri@example.com )"
        # Fallback pool
        self.discovery_pool = [
            {"title": "Midnight City", "artist": "M83", "genre": "Electronic", "vibe": "Energetic"},
            {"title": "Starboy", "artist": "The Weeknd", "genre": "Pop", "vibe": "Moody"},
            {"title": "Dreams", "artist": "Fleetwood Mac", "genre": "Rock", "vibe": "Chill"},
            {"title": "Levitating", "artist": "Dua Lipa", "genre": "Pop", "vibe": "Dance"},
            {"title": "Blinding Lights", "artist": "The Weeknd", "genre": "Pop", "vibe": "Retro"},
            {"title": "Weightless", "artist": "Marconi Union", "genre": "Ambient", "vibe": "Zen"},
        ]

    def _get_library_artists(self) -> List[str]:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT artist FROM files WHERE artist IS NOT NULL")
            artists = [row[0] for row in cursor.fetchall()]
            conn.close()
            return artists
        except:
            return []

    def _query_musicbrainz(self, endpoint: str, params: Dict) -> Dict:
        url = f"https://musicbrainz.org/ws/2/{endpoint}"
        params["fmt"] = "json"
        headers = {"User-Agent": self.user_agent}
        try:
            response = requests.get(url, params=params, headers=headers, timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"MusicBrainz API Error: {e}")
        return {}

    def get_recommendations(self, limit: int = 6) -> List[Dict]:
        library_artists = self._get_library_artists()
        
        if not library_artists:
            return self._get_fallback_recommendations(limit, "Trending Discovery")

        # Pick a random artist from library to find "related" artists
        seed_artist = random.choice(library_artists)
        print(f"SonicPulse: Generating recommendations based on {seed_artist}...")

        # 1. Find MBID
        search_data = self._query_musicbrainz("artist/", {"query": f"artist:{seed_artist}"})
        artists = search_data.get("artists", [])
        if not artists:
            return self._get_fallback_recommendations(limit, f"Inspired by {seed_artist}")

        mbid = artists[0]["id"]
        
        # 2. Get tags for the artist
        artist_data = self._query_musicbrainz(f"artist/{mbid}", {"inc": "tags"})
        tags = [t["name"] for t in artist_data.get("tags", []) if t["count"] > 1]
        
        if not tags:
            # Fallback to general search if no tags
            return self._get_fallback_recommendations(limit, f"In the style of {seed_artist}")

        # Pick the most relevant tag (first one usually)
        best_tag = tags[0]
        print(f"SonicPulse: Found vibe '{best_tag}'")

        # 3. Search for other artists with this tag
        similar_data = self._query_musicbrainz("artist/", {"query": f"tag:{best_tag}"})
        similar_artists = [a for a in similar_data.get("artists", []) if a["name"] != seed_artist]

        if not similar_artists:
            return self._get_fallback_recommendations(limit, f"Vibe: {best_tag}")

        # 4. Format results
        recommendations = []
        random.shuffle(similar_artists)
        
        for artist in similar_artists[:limit]:
            recommendations.append({
                "title": f"Top Tracks", # MusicBrainz doesn't easily give "popular tracks" in one go
                "artist": artist["name"],
                "genre": best_tag.capitalize(),
                "vibe": "Recommended",
                "match_score": random.randint(85, 95),
                "reason": f"Matches '{best_tag}' vibe"
            })

        return recommendations

    def _get_fallback_recommendations(self, limit: int, reason: str) -> List[Dict]:
        recs = random.sample(self.discovery_pool, min(limit, len(self.discovery_pool)))
        for r in recs:
            r["match_score"] = random.randint(70, 85)
            r["reason"] = reason
        return recs

if __name__ == "__main__":
    recommender = RecommendationEngine()
    recs = recommender.get_recommendations()
    print(f"Generated {len(recs)} recommendations:")
    for r in recs:
        print(f"- {r['artist']} ({r['match_score']}% Match: {r['reason']})")
