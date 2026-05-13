"""
Utility module for testing and debugging audio tagging functionality.
Can be used to test individual components without the GUI.
"""

import logging
from pathlib import Path
from audio_metadata import AudioMetadata
from file_scanner import FileScanner
from discogs_api import DiscogsAPI

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def test_audio_file_detection():
    """Test audio file detection."""
    logger.info("Testing audio file detection...")
    test_file = Path("test_audio.mp3")
    print(f"Is test_audio.mp3 an audio file? {AudioMetadata.is_audio_file(test_file)}")


def test_folder_scan(folder_path: str):
    """Test folder scanning."""
    logger.info(f"Testing folder scan: {folder_path}")
    files = FileScanner.scan_folder(Path(folder_path))
    
    if files:
        print(f"Found {len(files)} audio files:")
        for file_info in files[:5]:  # Show first 5
            print(f"  - {file_info['relative_path']}")
            print(f"    Artist: {file_info['folder_artist']}, Album: {file_info['folder_album']}")
    else:
        print("No audio files found")


def test_discogs_search(artist: str, album: str):
    """Test Discogs API search."""
    logger.info(f"Testing Discogs search: {artist} - {album}")
    
    api = DiscogsAPI()
    results = api.search_releases(artist, album)
    
    if results:
        print(f"Found {len(results)} results:")
        for result in results[:3]:  # Show first 3
            print(f"  - {result.get('title')} ({result.get('year')})")
            print(f"    ID: {result.get('id')}")
    else:
        print("No results found")


def test_metadata_extraction(release_id: int):
    """Test metadata extraction from a Discogs release."""
    logger.info(f"Testing metadata extraction: Release {release_id}")
    
    api = DiscogsAPI()
    release = api.get_release(release_id)
    
    if release:
        metadata = api.extract_metadata(release)
        print(f"Album: {metadata.get('album')}")
        print(f"Artist: {metadata.get('artist')}")
        print(f"Year: {metadata.get('year')}")
        print(f"Genre: {', '.join(metadata.get('genres', []))}")
        print(f"Tracks: {len(metadata.get('tracklist', []))}")
        
        for track in metadata.get('tracklist', [])[:5]:  # Show first 5 tracks
            print(f"  - {track.get('position')}: {track.get('title')}")
    else:
        print("Could not fetch release")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "scan" and len(sys.argv) > 2:
            test_folder_scan(sys.argv[2])
        elif command == "search" and len(sys.argv) > 3:
            test_discogs_search(sys.argv[2], sys.argv[3])
        elif command == "metadata" and len(sys.argv) > 2:
            test_metadata_extraction(int(sys.argv[2]))
        else:
            print("Usage:")
            print("  python tagger.py scan <folder_path>")
            print("  python tagger.py search <artist> <album>")
            print("  python tagger.py metadata <release_id>")
    else:
        print("Metadata Tagger - Utility Module")
        print("Use: python main.py to run the application")
        print("Or: python tagger.py <command> for testing")
