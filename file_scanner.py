"""
File scanner module.
Handles recursive folder scanning to find audio files and extract folder-based metadata.
"""

import logging
from pathlib import Path
from typing import List, Dict, Optional
from audio_metadata import AudioMetadata

logger = logging.getLogger(__name__)


class FileScanner:
    """Recursively scans folders to find audio files and extract metadata."""
    
    @staticmethod
    def scan_folder(root_path: Path) -> List[Dict]:
        """
        Recursively scan a folder for audio files.
        
        Args:
            root_path: Root folder to scan
            
        Returns:
            List of dictionaries with file info, extracted artist/album, and metadata status
        """
        results = []
        
        try:
            root_path = Path(root_path)
            logger.info(f"Scanning folder: {root_path}")
            
            if not root_path.is_dir():
                logger.error(f"Path is not a directory: {root_path}")
                return results
            
            # Recursively find all audio files
            for file_path in root_path.rglob("*"):
                if AudioMetadata.is_audio_file(file_path):
                    file_info = FileScanner._extract_file_info(file_path, root_path)
                    if file_info:
                        results.append(file_info)
            
            logger.info(f"Found {len(results)} audio files")
            return results
        
        except Exception as e:
            logger.error(f"Error scanning folder: {e}")
            return results
    
    @staticmethod
    def _extract_file_info(file_path: Path, root_path: Path) -> Optional[Dict]:
        """
        Extract file information including folder-based artist/album names.
        
        Assumes folder structure: RootPath/Artist/Album/Song.mp3
        
        Args:
            file_path: Path to audio file
            root_path: Root scanning path
            
        Returns:
            Dictionary with file info or None if extraction fails
        """
        try:
            # Get relative path from root
            relative_path = file_path.relative_to(root_path)
            parts = relative_path.parts
            
            # Extract artist and album from folder structure
            artist = ""
            album = ""
            
            if len(parts) >= 3:
                # Assume: Artist/Album/Track.mp3
                artist = parts[-3]
                album = parts[-2]
            elif len(parts) == 2:
                # Assume: Album/Track.mp3 (no artist folder)
                album = parts[-2]
            
            # Read existing metadata
            existing_metadata = AudioMetadata.read_tags(file_path)
            has_complete = AudioMetadata.has_complete_metadata(file_path)
            
            file_info = {
                "file_path": file_path,
                "relative_path": str(relative_path),
                "filename": file_path.stem,
                "extension": file_path.suffix.lower(),
                "folder_artist": artist,
                "folder_album": album,
                "existing_title": existing_metadata.get("title", ""),
                "existing_album": existing_metadata.get("album", ""),
                "existing_artist": existing_metadata.get("artist", ""),
                "has_complete_metadata": has_complete,
                "existing_metadata": existing_metadata
            }
            
            return file_info
        
        except Exception as e:
            logger.error(f"Error extracting file info from {file_path}: {e}")
            return None
    
    @staticmethod
    def group_by_album(files: List[Dict]) -> Dict[tuple, List[Dict]]:
        """
        Group audio files by artist/album combination.
        
        Args:
            files: List of file info dictionaries
            
        Returns:
            Dictionary with (artist, album) tuples as keys and file lists as values
        """
        grouped = {}
        
        for file_info in files:
            artist = file_info.get("folder_artist", "Unknown Artist")
            album = file_info.get("folder_album", "Unknown Album")
            key = (artist, album)
            
            if key not in grouped:
                grouped[key] = []
            
            grouped[key].append(file_info)
        
        logger.info(f"Grouped {len(files)} files into {len(grouped)} album(s)")
        return grouped
    
    @staticmethod
    def verify_artist_album(artist: str, album: str) -> bool:
        """
        Verify that artist and album names are valid (non-empty and reasonable length).
        
        Args:
            artist: Artist name
            album: Album name
            
        Returns:
            True if both are valid, False otherwise
        """
        if not artist or not album:
            return False
        
        if len(artist.strip()) == 0 or len(album.strip()) == 0:
            return False
        
        # Reject names that are just track numbers or single characters
        if artist.strip().isdigit() or album.strip().isdigit():
            return False
        
        if len(artist.strip()) < 2 or len(album.strip()) < 2:
            return False
        
        return True
