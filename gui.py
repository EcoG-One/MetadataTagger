"""
GUI module for the Metadata Tagger application.
Provides PyQt6 interface for user interactions.
"""

import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QMessageBox, QProgressBar,
    QDialog, QFormLayout, QLineEdit, QTextEdit, QComboBox, QSpinBox,
    QProgressDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QObject
from PyQt6.QtGui import QIcon, QPixmap

logger = logging.getLogger(__name__)


class TaggingWorker(QObject):
    """Worker thread for tagging operations."""
    
    progress = pyqtSignal(str)  # Status message
    progress_value = pyqtSignal(int)  # Progress percentage
    finished = pyqtSignal(bool, str)  # Success flag and message
    
    def __init__(self, files: List[Dict], metadata: Dict, artwork_bytes: Optional[bytes] = None):
        super().__init__()
        self.files = files
        self.metadata = metadata
        self.artwork_bytes = artwork_bytes
        self.cancelled = False
    
    def run(self):
        """Execute the tagging operation."""
        try:
            from audio_metadata import AudioMetadata
            
            total_files = len(self.files)
            successful = 0
            failed = 0
            
            for idx, file_info in enumerate(self.files):
                if self.cancelled:
                    self.finished.emit(False, "Operation cancelled by user")
                    return
                
                file_path = file_info.get("file_path")
                self.progress.emit(f"Tagging: {file_path.name}")
                
                # Prepare track-specific metadata
                track_metadata = metadata.copy()
                
                # Try to match track to file
                tracklist = metadata.get("tracklist", [])
                matched_track = AudioMetadata.match_track(file_info.get("filename"), tracklist)
                
                if matched_track:
                    track_metadata["title"] = matched_track.get("title", file_path.stem)
                    track_number = matched_track.get("position", "")
                    if track_number:
                        track_metadata["track_number"] = str(track_number).split()[0]
                
                # Write tags
                if AudioMetadata.write_tags(file_path, track_metadata, self.artwork_bytes):
                    successful += 1
                else:
                    failed += 1
                
                progress_pct = int((idx + 1) / total_files * 100)
                self.progress_value.emit(progress_pct)
            
            message = f"Tagging complete. Successfully tagged {successful} files"
            if failed > 0:
                message += f", {failed} failed."
            else:
                message += "."
            
            self.finished.emit(True, message)
        
        except Exception as e:
            logger.error(f"Error in tagging worker: {e}")
            self.finished.emit(False, f"Error: {str(e)}")
    
    def cancel(self):
        """Cancel the operation."""
        self.cancelled = True


class ConfirmationDialog(QDialog):
    """Dialog for user to confirm/edit artist and album information."""
    
    def __init__(self, parent, artist: str, album: str, file_count: int):
        super().__init__(parent)
        self.artist = artist
        self.album = album
        self.file_count = file_count
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("Confirm Album Information")
        self.setGeometry(100, 100, 500, 250)
        
        layout = QVBoxLayout()
        
        # Info label
        info_label = QLabel(f"Found {self.file_count} audio file(s).\n"
                           "Please confirm or edit the artist and album information:")
        layout.addWidget(info_label)
        
        # Form layout
        form_layout = QFormLayout()
        
        self.artist_input = QLineEdit(self.artist)
        form_layout.addRow("Artist:", self.artist_input)
        
        self.album_input = QLineEdit(self.album)
        form_layout.addRow("Album:", self.album_input)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        confirm_btn = QPushButton("Confirm & Search")
        confirm_btn.clicked.connect(self.accept)
        button_layout.addWidget(confirm_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def get_values(self):
        """Return the confirmed/edited values."""
        return self.artist_input.text(), self.album_input.text()


class SearchResultDialog(QDialog):
    """Dialog to display search results and let user select or retry."""
    
    def __init__(self, parent, results: List[Dict]):
        super().__init__(parent)
        self.results = results
        self.selected_result = None
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("Search Results")
        self.setGeometry(100, 100, 600, 400)
        
        layout = QVBoxLayout()
        
        # Results combo box
        label = QLabel("Select the correct release:")
        layout.addWidget(label)
        
        self.combo = QComboBox()
        for result in self.results:
            title = result.get("title", "Unknown")
            year = result.get("year", "")
            label_text = f"{title} ({year})" if year else title
            self.combo.addItem(label_text, result)
        
        layout.addWidget(self.combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        select_btn = QPushButton("Select")
        select_btn.clicked.connect(self.on_select)
        button_layout.addWidget(select_btn)
        
        retry_btn = QPushButton("Retry with Different Search")
        retry_btn.clicked.connect(self.on_retry)
        button_layout.addWidget(retry_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def on_select(self):
        """User selected a result."""
        self.selected_result = self.combo.currentData()
        self.accept()
    
    def on_retry(self):
        """User wants to retry search."""
        self.selected_result = "RETRY"
        self.accept()


class RetrySearchDialog(QDialog):
    """Dialog for user to enter new search criteria."""
    
    def __init__(self, parent, current_artist: str, current_album: str):
        super().__init__(parent)
        self.current_artist = current_artist
        self.current_album = current_album
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("Retry Search")
        self.setGeometry(100, 100, 500, 250)
        
        layout = QVBoxLayout()
        
        info_label = QLabel("Discogs search did not find the album.\n"
                           "Please try with different information:")
        layout.addWidget(info_label)
        
        form_layout = QFormLayout()
        
        self.artist_input = QLineEdit(self.current_artist)
        form_layout.addRow("Artist:", self.artist_input)
        
        self.album_input = QLineEdit(self.current_album)
        form_layout.addRow("Album:", self.album_input)
        
        layout.addLayout(form_layout)
        
        button_layout = QHBoxLayout()
        
        retry_btn = QPushButton("Retry Search")
        retry_btn.clicked.connect(self.accept)
        button_layout.addWidget(retry_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def get_values(self):
        """Return the new search criteria."""
        return self.artist_input.text(), self.album_input.text()


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.selected_folder = None
        self.files = []
        self.current_album_group = None
        self.init_ui()
    
    def init_ui(self):
        """Initialize the main UI."""
        self.setWindowTitle("Metadata Tagger - Discogs Audio File Tagger")
        self.setGeometry(100, 100, 700, 500)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Metadata Tagger")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # Instructions
        instructions = QLabel(
            "This application will automatically tag your audio files using the Discogs API.\n"
            "1. Select a folder containing audio files\n"
            "2. Confirm the artist and album information\n"
            "3. Let the application search and tag your files"
        )
        layout.addWidget(instructions)
        
        # Folder selection
        folder_layout = QHBoxLayout()
        
        self.folder_label = QLabel("No folder selected")
        folder_layout.addWidget(QLabel("Folder:"))
        folder_layout.addWidget(self.folder_label)
        
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self.on_browse)
        folder_layout.addWidget(browse_btn)
        
        layout.addLayout(folder_layout)
        
        # Status text area
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(200)
        layout.addWidget(self.status_text)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        start_btn = QPushButton("Start Tagging")
        start_btn.clicked.connect(self.on_start)
        button_layout.addWidget(start_btn)
        
        exit_btn = QPushButton("Exit")
        exit_btn.clicked.connect(self.close)
        button_layout.addWidget(exit_btn)
        
        layout.addLayout(button_layout)
        
        # Stretch
        layout.addStretch()
        
        central_widget.setLayout(layout)
    
    def on_browse(self):
        """Handle folder selection."""
        folder = QFileDialog.getExistingDirectory(self, "Select Folder to Scan")
        if folder:
            self.selected_folder = Path(folder)
            self.folder_label.setText(str(self.selected_folder))
            self.log(f"Selected folder: {self.selected_folder}")
    
    def on_start(self):
        """Handle start button click."""
        if not self.selected_folder:
            QMessageBox.warning(self, "No Folder Selected", "Please select a folder first.")
            return
        
        self.start_tagging()
    
    def start_tagging(self):
        """Start the tagging process."""
        try:
            from file_scanner import FileScanner
            from discogs_api import DiscogsAPI
            
            self.log("Scanning folder for audio files...")
            
            # Scan for audio files
            files = FileScanner.scan_folder(self.selected_folder)
            
            if not files:
                QMessageBox.warning(self, "No Audio Files", 
                                   "No audio files found in the selected folder.")
                return
            
            self.files = files
            self.log(f"Found {len(files)} audio file(s)")
            
            # Group by album
            grouped = FileScanner.group_by_album(files)
            
            if not grouped:
                QMessageBox.warning(self, "No Audio Files", 
                                   "Could not group audio files.")
                return
            
            # Process first group
            self.process_album_group(grouped)
        
        except Exception as e:
            logger.error(f"Error in start_tagging: {e}")
            QMessageBox.critical(self, "Error", f"Error: {str(e)}")
    
    def process_album_group(self, grouped: Dict):
        """Process an album group for tagging."""
        try:
            if not grouped:
                self.log("All albums processed!")
                return
            
            # Get first group
            (artist, album), files = next(iter(grouped.items()))
            
            self.log(f"\nProcessing: {artist} - {album} ({len(files)} file(s))")
            
            # Check if artist/album are valid
            from file_scanner import FileScanner
            if not FileScanner.verify_artist_album(artist, album):
                self.log("Invalid artist/album names detected. Skipping group.")
                # Remove and continue with next
                del grouped[(artist, album)]
                self.process_album_group(grouped)
                return
            
            # Show confirmation dialog
            dialog = ConfirmationDialog(self, artist, album, len(files))
            if dialog.exec() != QDialog.DialogCode.Accepted:
                self.log("Operation cancelled by user.")
                return
            
            confirmed_artist, confirmed_album = dialog.get_values()
            
            # Search Discogs
            self.search_and_tag(confirmed_artist, confirmed_album, files, grouped)
        
        except Exception as e:
            logger.error(f"Error in process_album_group: {e}")
            QMessageBox.critical(self, "Error", f"Error: {str(e)}")
    
    def search_and_tag(self, artist: str, album: str, files: List[Dict], 
                      grouped: Dict, retry_count: int = 0):
        """Search Discogs and tag files."""
        try:
            from discogs_api import DiscogsAPI
            
            api = DiscogsAPI()
            
            self.log(f"Searching Discogs for: {artist} - {album}")
            results = api.search_releases(artist, album)
            
            if not results:
                self.log("No results found on Discogs.")
                self.on_search_failure(artist, album, files, grouped, retry_count)
                return
            
            # Show results dialog
            dialog = SearchResultDialog(self, results)
            if dialog.exec() != QDialog.DialogCode.Accepted:
                self.log("Search cancelled by user.")
                return
            
            selected = dialog.selected_result
            
            if selected == "RETRY":
                retry_dialog = RetrySearchDialog(self, artist, album)
                if retry_dialog.exec() != QDialog.DialogCode.Accepted:
                    self.log("Retry cancelled.")
                    return
                new_artist, new_album = retry_dialog.get_values()
                self.search_and_tag(new_artist, new_album, files, grouped, retry_count + 1)
                return
            
            if not selected:
                self.log("No result selected.")
                return
            
            # Get release details
            release_id = selected.get("id")
            release = api.get_release(release_id)
            
            if not release:
                self.log("Could not fetch release details.")
                return
            
            # Extract metadata
            metadata = api.extract_metadata(release)
            
            # Get artwork
            artwork_bytes = api.get_album_artwork(release)
            
            self.log(f"Found: {metadata['artist']} - {metadata['album']}")
            self.log(f"Tracks: {len(metadata.get('tracklist', []))}")
            
            # Tag files
            self.tag_files(files, metadata, artwork_bytes, grouped)
        
        except Exception as e:
            logger.error(f"Error in search_and_tag: {e}")
            QMessageBox.critical(self, "Error", f"Error: {str(e)}")
    
    def on_search_failure(self, artist: str, album: str, files: List[Dict], 
                         grouped: Dict, retry_count: int):
        """Handle search failure."""
        if retry_count >= 2:  # Max 2 retries
            reply = QMessageBox.question(
                self, "Too Many Failures",
                "Search failed multiple times. Continue with next album group?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                # Remove this group and continue
                key = (artist, album)
                if key in grouped:
                    del grouped[key]
                self.process_album_group(grouped)
            return
        
        # Offer to retry
        retry_dialog = RetrySearchDialog(self, artist, album)
        if retry_dialog.exec() != QDialog.DialogCode.Accepted:
            # Continue with next group
            key = (artist, album)
            if key in grouped:
                del grouped[key]
            self.process_album_group(grouped)
            return
        
        new_artist, new_album = retry_dialog.get_values()
        self.search_and_tag(new_artist, new_album, files, grouped, retry_count + 1)
    
    def tag_files(self, files: List[Dict], metadata: Dict, artwork_bytes: Optional[bytes],
                 grouped: Dict):
        """Tag audio files with metadata."""
        try:
            self.log(f"Tagging {len(files)} file(s)...")
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            
            # Create and run worker thread
            worker = TaggingWorker(files, metadata, artwork_bytes)
            thread = QThread()
            worker.moveToThread(thread)
            
            thread.started.connect(worker.run)
            worker.progress.connect(self.log)
            worker.progress_value.connect(self.progress_bar.setValue)
            worker.finished.connect(lambda success, msg: self.on_tagging_finished(
                success, msg, thread, grouped))
            
            thread.start()
        
        except Exception as e:
            logger.error(f"Error in tag_files: {e}")
            QMessageBox.critical(self, "Error", f"Error: {str(e)}")
    
    def on_tagging_finished(self, success: bool, message: str, thread: QThread, grouped: Dict):
        """Handle tagging completion."""
        thread.quit()
        thread.wait()
        
        self.log(message)
        self.progress_bar.setVisible(False)
        
        if success:
            # Continue with next group
            key = next(iter(grouped.keys())) if grouped else None
            if key:
                del grouped[key]
            
            if grouped:
                self.log("\nProcessing next album...")
                self.process_album_group(grouped)
            else:
                self.log("All albums have been processed!")
                QMessageBox.information(self, "Complete", "All albums have been tagged!")
    
    def log(self, message: str):
        """Log a message to the status text area."""
        self.status_text.append(message)
        logger.info(message)


def main():
    """Start the application."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
