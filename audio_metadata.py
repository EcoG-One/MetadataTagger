"""
Audio metadata module.
Handles reading and writing tags to audio files using mutagen.
"""

import logging
from pathlib import Path
from typing import Dict, Optional, List
import music_tag
from io import BytesIO

logger = logging.getLogger(__name__)


class AudioMetadata:
    """Handles reading and writing metadata to audio files."""
    
    SUPPORTED_EXTENSIONS = {'.mp3', '.flac', '.m4a', '.wav', '.ogg'}
    
    @staticmethod
    def is_audio_file(file_path: Path) -> bool:
        """Check if file is a supported audio format."""
        return file_path.suffix.lower() in AudioMetadata.SUPPORTED_EXTENSIONS
    
    @staticmethod
    def read_tags(file_path: Path) -> Dict:
        """
        Read existing metadata from an audio file.
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Dictionary with existing tags
        """
        try:
            if not AudioMetadata.is_audio_file(file_path):
                logger.warning(f"Unsupported file format: {file_path}")
                return {}
            
            logger.debug(f"Reading tags from: {file_path.name}")
            tags = music_tag.load(str(file_path))
            
            # Extract common tags
            metadata = {
                "title": str(tags.get("title", "")),
                "album": str(tags.get("album", "")),
                "artist": str(tags.get("artist", "")),
                "album_artist": str(tags.get("albumartist", "")),
                "track_number": str(tags.get("tracknumber", "")),
                "year": str(tags.get("year", "")),
                "genre": str(tags.get("genre", "")),
                "comment": str(tags.get("comments", "")),
            }
            
            return metadata
        
        except Exception as e:
            logger.error(f"Error reading tags from {file_path}: {e}")
            return {}
    
    @staticmethod
    def has_complete_metadata(file_path: Path) -> bool:
        """
        Check if audio file has complete metadata.
        
        Args:
            file_path: Path to audio file
            
        Returns:
            True if file has artist, album, and title; False otherwise
        """
        try:
            tags = music_tag.load(str(file_path))
            
            has_artist = bool(str(tags.get("artist", "")).strip())
            has_album = bool(str(tags.get("album", "")).strip())
            has_title = bool(str(tags.get("title", "")).strip())
            
            return has_artist and has_album and has_title
        
        except Exception as e:
            logger.error(f"Error checking metadata completeness: {e}")
            return False
    
    @staticmethod
    def write_tags(file_path: Path, metadata: Dict, artwork_bytes: Optional[bytes] = None,
                   overwrite: bool = False) -> bool:
        """
        Write metadata tags to an audio file.
        
        Args:
            file_path: Path to audio file
            metadata: Dictionary with tags to write
            artwork_bytes: Optional image bytes for album art
            overwrite: If True, overwrite existing tags; if False, only fill empty fields
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not AudioMetadata.is_audio_file(file_path):
                logger.warning(f"Unsupported file format: {file_path}")
                return False
            
            logger.info(f"Writing tags to: {file_path.name}")
            tags = music_tag.load(str(file_path))
            
            # Map metadata to tag fields
            tag_mapping = {
                "title": "title",
                "album": "album",
                "artist": "artist",
                "album_artist": "albumartist",
                "track_number": "tracknumber",
                "year": "year",
                "genre": "genre",
                "comment": "comments"
            }
            
            for meta_key, tag_key in tag_mapping.items():
                if meta_key in metadata and metadata[meta_key]:
                    existing_value = str(tags.get(tag_key, "")).strip()
                    
                    # Only write if empty or overwrite is True
                    if overwrite or not existing_value:
                        tags[tag_key] = str(metadata[meta_key])
                        logger.debug(f"  {tag_key}: {metadata[meta_key]}")
            
            # Write album art if provided
            if artwork_bytes:
                try:
                    logger.debug("Writing album artwork...")
                    tags["artwork"] = artwork_bytes
                except Exception as e:
                    logger.warning(f"Could not write artwork: {e}")
            
            # Save the tags
            tags.save()
            logger.info(f"Successfully saved tags to: {file_path.name}")
            return True
        
        except Exception as e:
            logger.error(f"Error writing tags to {file_path}: {e}")
            return False
    
    @staticmethod
    def match_track(filename: str, track_list: List[Dict]) -> Optional[Dict]:
        """
        Match a local audio file to a track in the release tracklist.
        Uses fuzzy matching to find the best match.
        
        Args:
            filename: Name of audio file (without extension)
            track_list: List of track dictionaries from Discogs
            
        Returns:
            Best matching track dictionary or None
        """
        try:
            from rapidfuzz import fuzz
            
            if not track_list:
                logger.warning("Empty tracklist provided")
                return None
            
            # Clean filename for comparison
            clean_filename = Path(filename).stem.lower()
            best_score = 0
            best_match = None
            
            for track in track_list:
                track_title = track.get("title", "").lower()
                score = fuzz.token_set_ratio(clean_filename, track_title)
                
                if score > best_score:
                    best_score = score
                    best_match = track
            
            # Only return if match score is above threshold (50%)
            if best_score > 50:
                logger.debug(f"Matched '{clean_filename}' to '{best_match['title']}' "
                           f"(score: {best_score})")
                return best_match
            else:
                logger.debug(f"No good match found for '{clean_filename}'")
                return None
        
        except Exception as e:
            logger.error(f"Error matching track: {e}")
            return None
