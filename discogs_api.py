"""
Discogs API integration module.
Handles all interactions with the Discogs API for album/track metadata retrieval.
"""

import logging
import time
from typing import List, Dict, Optional
import requests
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

# Discogs API credentials
CONSUMER_KEY = "hMNvxxDDlCjDRaiNBNqu"
CONSUMER_SECRET = "EIhampIcfkyKRGXYEhNEFKqhIXRPTKvA"
USER_AGENT = "MetadataTagger/0.9 (contact: ecog@outlook.de)"
DISCOGS_API_BASE = "https://api.discogs.com"


class DiscogsAPI:
    """Handles Discogs API interactions with rate limiting and error handling."""
    
    def __init__(self):
        """Initialize the Discogs API client."""
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": USER_AGENT,
            "Authorization": f"Discogs key={CONSUMER_KEY}, secret={CONSUMER_SECRET}"
        })
        self.rate_limit_remaining = 60
        self.rate_limit_reset = 0
    
    def _handle_rate_limit(self, response):
        """Handle Discogs API rate limiting."""
        if "X-Discogs-Ratelimit-Remaining" in response.headers:
            self.rate_limit_remaining = int(response.headers["X-Discogs-Ratelimit-Remaining"])
        
        if response.status_code == 429:  # Too Many Requests
            reset_time = int(response.headers.get("X-Discogs-Ratelimit-Reset", 60))
            logger.warning(f"Rate limited. Waiting {reset_time} seconds...")
            time.sleep(reset_time + 1)
            return True
        return False
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Make an authenticated request to the Discogs API.
        
        Args:
            endpoint: API endpoint (e.g., '/releases/123456')
            params: Query parameters
            
        Returns:
            JSON response as dictionary
        """
        params = params or {}
        url = f"{DISCOGS_API_BASE}{endpoint}"
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            
            if self._handle_rate_limit(response):
                return self._request(endpoint, params)
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Discogs API request failed: {e}")
            raise
    
    def search_releases(self, artist: str, album: str, limit: int = 5) -> List[Dict]:
        """
        Search for album releases by artist and album name.
        
        Args:
            artist: Artist name
            album: Album name
            limit: Maximum number of results
            
        Returns:
            List of release dictionaries
        """
        try:
            query = f"{artist} {album}"
            params = {
                "q": query,
                "type": "release",
                "limit": limit
            }
            
            logger.info(f"Searching Discogs for: {query}")
            data = self._request("/database/search", params=params)
            
            results = data.get("results", [])
            logger.info(f"Found {len(results)} results")
            return results
        
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def get_release(self, release_id: int) -> Optional[Dict]:
        """
        Get detailed information about a specific release.
        
        Args:
            release_id: Discogs release ID
            
        Returns:
            Release dictionary with full details
        """
        try:
            logger.info(f"Fetching release details: {release_id}")
            release = self._request(f"/releases/{release_id}")
            return release
        
        except Exception as e:
            logger.error(f"Failed to fetch release {release_id}: {e}")
            return None
    
    def extract_tracklist(self, release: Dict) -> List[Dict]:
        """
        Extract track information from a release.
        
        Args:
            release: Release dictionary from API
            
        Returns:
            List of track dictionaries with title, position, etc.
        """
        tracks = []
        try:
            tracklist = release.get("tracklist", [])
            
            for track in tracklist:
                # Skip sub-tracks and non-audio tracks
                if track.get("type_") == "track":
                    track_info = {
                        "title": track.get("title", "Unknown"),
                        "position": track.get("position", ""),
                        "duration": track.get("duration", ""),
                        "artists": [artist.get("name", "Unknown") 
                                   for artist in track.get("artists", [])]
                    }
                    tracks.append(track_info)
            
            logger.info(f"Extracted {len(tracks)} tracks from release")
            return tracks
        
        except Exception as e:
            logger.error(f"Error extracting tracklist: {e}")
            return []
    
    def extract_metadata(self, release: Dict) -> Dict:
        """
        Extract complete metadata from a release.
        
        Args:
            release: Release dictionary from API
            
        Returns:
            Dictionary with album metadata
        """
        try:
            artists = release.get("artists", [])
            main_artist = artists[0].get("name", "Unknown") if artists else "Unknown"
            
            metadata = {
                "album": release.get("title", "Unknown"),
                "artist": main_artist,
                "year": release.get("year", ""),
                "genres": release.get("genres", []),
                "styles": release.get("styles", []),
                "country": release.get("country", ""),
                "label": ", ".join([label.get("name", "Unknown") 
                                   for label in release.get("labels", [])]),
                "images": release.get("images", []),
                "tracklist": self.extract_tracklist(release)
            }
            
            logger.info(f"Extracted metadata for: {metadata['artist']} - {metadata['album']}")
            return metadata
        
        except Exception as e:
            logger.error(f"Error extracting metadata: {e}")
            return {}
    
    def get_album_artwork(self, release: Dict) -> Optional[bytes]:
        """
        Download album artwork from a release.
        
        Args:
            release: Release dictionary from API
            
        Returns:
            Image bytes or None
        """
        try:
            images = release.get("images", [])
            if not images:
                logger.warning("No images available for release")
                return None
            
            # Get the primary image (usually cover art)
            primary_image = next((img for img in images if img.get("type") == "primary"), 
                                None)
            if not primary_image:
                primary_image = images[0]
            
            image_url = primary_image.get("uri", "")
            if not image_url:
                logger.warning("No image URI available")
                return None
            
            logger.info(f"Downloading artwork: {image_url}")
            response = self.session.get(image_url, timeout=10)
            response.raise_for_status()
            
            return response.content
        
        except Exception as e:
            logger.error(f"Failed to download artwork: {e}")
            return None
