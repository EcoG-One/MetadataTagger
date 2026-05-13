#!/usr/bin/env python3
"""
Metadata Tagger Application
Automatically tags audio files using the Discogs API.

This application provides a GUI to:
1. Select a folder containing audio files
2. Extract artist/album information from folder structure
3. Search the Discogs API for matching releases
4. Write metadata tags to audio files

Supported formats: MP3, FLAC, M4A, WAV, OGG
"""

import sys
import logging
from gui import main

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


if __name__ == "__main__":
    logger.info("Starting Metadata Tagger Application")
    try:
        main()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)

    def search_release(self, artist: str, album: str):
        query = f"{artist} {album}"
        results = self._request("/database/search", {"q": query, "type": "release"})
        return results.get('results', [])

    def get_release_details(self, release_id: int):
        return self._request(f"/releases/{release_id}")

# --- GUI Dialogs ---

class ConfirmMetadataDialog(QDialog):
    def __init__(self, artist, album, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Confirm Album Info")
        layout = QFormLayout(self)

        self.artist_input = QLineEdit(artist)
        self.album_input = QLineEdit(album)
        
        layout.addRow("Artist:", self.artist_input)
        layout.addRow("Album:", self.album_input)

        btns = QHBoxLayout()
        self.btn_ok = QPushButton("Confirm")
        self.btn_cancel = QPushButton("Cancel")
        self.btn_ok.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)
        btns.addWidget(self.btn_ok)
        btns.addWidget(self.btn_cancel)
        layout.addRow(btns)

    def get_values(self):
        return self.artist_input.text(), self.album_input.text()

# --- Processing Thread ---

class TaggingWorker(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(bool, str)
    request_confirmation = pyqtSignal(str, str) # Artist, Album

    def __init__(self, root_folder, api_client):
        super().__init__()
        self.root_folder = root_folder
        self.api_client = api_client
        self._stop_requested = False

    def run(self):
        try:
            # 1. Scan for folders containing audio files
            albums_to_process = self.find_albums()
            total_albums = len(albums_to_process)
            
            for idx, album_path in enumerate(albums_to_process):
                if self._stop_requested: break
                
                # Extract Artist/Album from path
                # Music/Artist/Album/...
                folder_parts = list(album_path.parts)
                album_name = folder_parts[-1]
                artist_name = folder_parts[-2] if len(folder_parts) > 1 else "Unknown"

                self.progress.emit(int((idx/total_albums)*100), f"Processing {album_name}...")
                
                # Logic for User Confirmation (This is handled by the main window via signal)
                # For this threaded implementation, we use a blocking mechanism or simplified flow
                # In a real app, you'd use a state machine. Here we will assume pre-validated lists 
                # or trigger the UI to pause.
                
                # Search Discogs
                release_data = self.fetch_discogs_data(artist_name, album_name)
                if not release_data:
                    continue

                self.apply_tags(album_path, release_data)

            self.finished.emit(True, "Tagging process completed.")
        except Exception as e:
            self.finished.emit(False, str(e))

    def find_albums(self) -> List[Path]:
        albums = set()
        for root, dirs, files in os.walk(self.root_folder):
            if any(f.lower().endswith(tuple(AUDIO_EXTENSIONS)) for f in files):
                albums.add(Path(root))
        return list(albums)

    def fetch_discogs_data(self, artist, album):
        results = self.api_client.search_release(artist, album)
        if not results: return None
        
        # Get the first result's detailed info
        release_id = results[0]['id']
        return self.api_client.get_release_details(release_id)

    def apply_tags(self, folder_path, release_data):
        album_title = release_data.get('title', 'Unknown Album')
        artist_name = " ".join([a.get('name', '') for a in release_data.get('artists', [])])
        year = str(release_data.get('year', ''))
