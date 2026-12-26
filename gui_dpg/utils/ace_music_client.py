#!/usr/bin/env python3
"""ACE-Music API client for ace-fm1."""

import requests
from typing import Optional, Dict, List, Any
from pathlib import Path


class AceMusicClient:
    """Client for ACE-Music API."""
    
    def __init__(self, base_url: str = "http://localhost:23765"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def get_info(self) -> Dict[str, Any]:
        """Get service status and readiness."""
        resp = self.session.get(f"{self.base_url}/api/info", timeout=10)
        resp.raise_for_status()
        return resp.json()
    
    def list_songs(self) -> List[Dict[str, Any]]:
        """List all songs in library with pagination support.
        
        Note: Songs are at /api/sessions, not /api/library which returns workspaces/playlists.
        Follows pagination cursor until 'more' is false or max pages reached.
        """
        all_songs = []
        offset = 0
        max_pages = 50  # Safety limit to prevent infinite loops
        
        for page in range(max_pages):
            params = {'offset': offset, 'limit': 100}
            resp = self.session.get(f"{self.base_url}/api/sessions", params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            
            sessions = data.get('sessions', [])
            all_songs.extend(sessions)
            
            # Check if there are more pages
            if not data.get('more', False):
                break
            
            # Move to next page (assuming offset-based pagination)
            offset += len(sessions)
            
            # Safety check: if we got no results, stop
            if not sessions:
                break
        
        return all_songs
    
    def get_song(self, song_id: str) -> Dict[str, Any]:
        """Get detailed information about a specific song."""
        resp = self.session.get(f"{self.base_url}/api/sessions/{song_id}", timeout=10)
        resp.raise_for_status()
        return resp.json()
    
    def get_song_status(self, song_id: str) -> Dict[str, Any]:
        """Check song generation status."""
        resp = self.session.get(f"{self.base_url}/api/sessions/{song_id}", timeout=10)
        resp.raise_for_status()
        return resp.json()
    
    def get_abc(self, song_id: str) -> Optional[str]:
        """Fetch ABC notation for a song via POST /api/sessions/{id}/score.
        
        Returns the ABC text, or None if unavailable.
        """
        try:
            resp = self.session.post(
                f"{self.base_url}/api/sessions/{song_id}/score",
                headers={"Content-Type": "application/json"},
                json={},
                timeout=30
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get('abc')
        except Exception as e:
            print(f"Error fetching ABC: {e}")
            return None
    
    def download_abc(self, song_id: str, output_path: Path) -> bool:
        """Download ABC score for a song to a file."""
        abc_text = self.get_abc(song_id)
        if abc_text is None:
            return False
        try:
            output_path.write_text(abc_text, encoding='utf-8')
            return True
        except Exception as e:
            print(f"Error writing ABC file: {e}")
            return False
    
    def download_midi(self, song_id: str, output_path: Path) -> bool:
        """Download MIDI file for a song."""
        try:
            resp = self.session.get(
                f"{self.base_url}/api/sessions/{song_id}/midi/download",
                timeout=30
            )
            resp.raise_for_status()
            output_path.write_bytes(resp.content)
            return True
        except Exception as e:
            print(f"Error downloading MIDI: {e}")
            return False
    
    def download_flac(self, song_id: str, output_path: Path) -> bool:
        """Download FLAC audio for a song."""
        try:
            resp = self.session.get(
                f"{self.base_url}/api/sessions/{song_id}/flac",
                timeout=60
            )
            resp.raise_for_status()
            output_path.write_bytes(resp.content)
            return True
        except Exception as e:
            print(f"Error downloading FLAC: {e}")
            return False
    
    def export_midi(self, song_id: str) -> bool:
        """Request MIDI extraction from generated song."""
        try:
            resp = self.session.post(
                f"{self.base_url}/api/sessions/{song_id}/midi",
                timeout=30
            )
            resp.raise_for_status()
            return True
        except Exception as e:
            print(f"Error requesting MIDI export: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test connection to ACE-Music service."""
        try:
            info = self.get_info()
            return info.get('readiness') == 'ready'
        except Exception:
            return False