# Metadata Tagger - Discogs Audio File Tagger

A Python desktop application with PyQt6 GUI for automatically tagging audio files using the Discogs API.

## Features

### Core Functionality
- **Folder Selection**: Browse and select a root folder to scan recursively
- **Audio File Detection**: Supports MP3, FLAC, M4A, WAV, OGG
- **Smart Metadata Extraction**: Automatically extracts artist and album names from folder structure (e.g., `Music/Artist/Album/Track.mp3`)
- **User Confirmation**: Display and edit extracted artist/album information before searching
- **Discogs API Integration**: Search for albums and retrieve complete metadata including:
  - Artist and album information
  - Track titles and positions
  - Year, genre, styles
  - Album artwork
- **Intelligent Track Matching**: Fuzzy matching to correctly associate local files with Discogs track information
- **Tag Writing**: Writes metadata to audio files with support for album art embedding
- **Error Handling**: Graceful handling of search failures with retry options
- **Rate Limiting**: Respects Discogs API rate limits

### Technical Features
- **Modular Architecture**: Clean separation of concerns with dedicated modules
- **Logging**: Comprehensive logging for debugging and monitoring
- **Progress Indicators**: Visual feedback during processing
- **Cross-platform**: Works on Windows, macOS, and Linux

## Project Structure

```
MetadataTagger/
├── main.py              # Application entry point
├── gui.py               # PyQt6 GUI implementation
├── discogs_api.py       # Discogs API client
├── audio_metadata.py    # Audio tag reading/writing
├── file_scanner.py      # Recursive file scanning
├── tagger.py            # Utility module for testing
├── requirements.txt     # Python dependencies
└── readme.md            # This file
```

## Module Details

### `discogs_api.py` - Discogs API Client
- Handles authenticated requests to the Discogs API
- Implements rate limiting with automatic retry
- Searches for releases by artist and album
- Retrieves detailed release information
- Extracts track lists and metadata
- Downloads album artwork

**Key Classes**:
- `DiscogsAPI`: Main API client with retry logic and rate limiting

### `audio_metadata.py` - Audio Metadata Manager
- Reads existing metadata from audio files
- Writes tags to audio files using mutagen
- Checks for complete metadata presence
- Performs fuzzy matching between local files and Discogs tracks
- Supports album art embedding

**Key Classes**:
- `AudioMetadata`: Handles all audio tag operations

### `file_scanner.py` - File Scanner
- Recursively scans folders for audio files
- Extracts artist/album from folder structure
- Groups files by album
- Validates artist/album names

**Key Classes**:
- `FileScanner`: Folder scanning and metadata extraction

### `gui.py` - GUI Components
- Main application window with folder selection
- Confirmation dialog for artist/album editing
- Search results display with selection
- Retry dialog for failed searches
- Worker thread for background tagging operations

**Key Classes**:
- `MainWindow`: Main application window
- `ConfirmationDialog`: Artist/album confirmation
- `SearchResultDialog`: Display and select search results
- `RetrySearchDialog`: Retry with new search criteria
- `TaggingWorker`: Background tagging thread

## Installation

### Requirements
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or navigate to the project directory**:
   ```bash
   cd MetadataTagger
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**:
   - Windows:
     ```bash
     .venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the Application

```bash
python main.py
```

The GUI window will open with the following workflow:

1. **Select Folder**: Click "Browse..." to select a folder containing audio files
2. **Confirm Information**: The app will extract artist/album from folder structure and ask for confirmation
3. **Edit if Needed**: Edit the artist/album names if necessary
4. **Search**: The app searches Discogs for the album
5. **Select Release**: Choose the correct release from search results
6. **Tagging**: The app writes metadata to all audio files in the folder

### Testing Components

Test individual components without the GUI:

```bash
# Scan a folder for audio files
python tagger.py scan "C:/Music/MyFolder"

# Search Discogs for an album
python tagger.py search "Pink Floyd" "The Wall"

# Get metadata from a specific Discogs release
python tagger.py metadata 12345
```

## Folder Structure Requirements

For best results, organize audio files in the following structure:

```
Music/
├── Artist Name 1/
│   ├── Album Name 1/
│   │   ├── 01 - Track 1.mp3
│   │   ├── 02 - Track 2.mp3
│   │   └── ...
│   └── Album Name 2/
│       └── ...
└── Artist Name 2/
    └── ...
```

The application will extract:
- **Artist**: Parent folder name (e.g., "Artist Name 1")
- **Album**: Album folder name (e.g., "Album Name 1")

## API Credentials

The application uses the following Discogs API credentials (provided):
- Consumer Key: `hMNvxxDDlCjDRaiNBNqu`
- Consumer Secret: `EIhampIcfkyKRGXYEhNEFKqhIXRPTKvA`
- User Agent: `MetadataTagger/0.9 (contact: ecog@outlook.de)`

These credentials allow authenticated API requests with higher rate limits.

## Supported Audio Formats

- MP3 (.mp3)
- FLAC (.flac)
- M4A (.m4a)
- WAV (.wav)
- OGG (.ogg)

## Features & Capabilities

### Metadata Tagging
The application writes the following metadata to audio files:
- Track Title
- Album Name
- Artist Name
- Album Artist
- Track Number
- Release Year
- Genre
- Album Artwork (when available)

### Fuzzy Matching
The application uses fuzzy string matching to intelligently associate local audio files with Discogs track information, even when filenames don't exactly match track titles.

### Rate Limiting
Discogs API has rate limits (default: 60 requests/minute for authenticated users). The application automatically:
- Monitors remaining rate limit
- Waits when approaching limits
- Implements exponential backoff for retries

### Error Handling
If a search fails:
1. User can retry with modified artist/album names
2. Can skip the album and continue with the next group
3. Can cancel the entire operation

## Logging

The application logs all operations to the console and the status text area in the GUI. Log levels:
- **INFO**: General operations and progress
- **DEBUG**: Detailed tag operations
- **WARNING**: Non-critical issues (e.g., missing artwork)
- **ERROR**: Critical failures

## Troubleshooting

### "No audio files found"
- Ensure your folder contains supported audio file formats
- Check that files are named with their extensions

### "Search didn't find the album"
- Try with different artist or album spelling
- Search for a specific track if available
- Check Discogs manually for the release

### "Could not write tags to file"
- Ensure the file is not locked by another application
- Verify file permissions
- Check that the file format is supported

### Rate Limiting Issues
- The app will automatically wait if rate limited
- Consider processing in batches if tagging many albums

## Dependencies

See `requirements.txt` for complete list:
- `PyQt6` - GUI framework
- `music-tag` - Audio metadata reading/writing
- `mutagen` - Audio format support
- `requests` - HTTP client
- `rapidfuzz` - Fuzzy string matching
- `python-Levenshtein` - String similarity
- `discogs-client` - Discogs API (optional)
- `pillow` - Image handling
- `tenacity` - Retry logic

## Performance Considerations

- **Large Folders**: Scanning very large folders may take some time
- **API Rate Limiting**: Searching many albums may hit API limits (the app handles this automatically)
- **File I/O**: Writing tags to many files can take time (shown with progress bar)

## Cross-platform Compatibility

The application is designed to work on:
- ✅ Windows
- ✅ macOS
- ✅ Linux

All file paths use Python's `pathlib.Path` for cross-platform compatibility.

## Future Enhancements

Potential improvements:
- Batch processing of multiple folders
- User configuration file for preferences
- Database caching of Discogs searches
- Manual track-to-file mapping interface
- Support for additional audio formats
- Discogs collection management integration

## License

[Add your license information here]

## Contact

For issues or questions, contact: ecog@outlook.de

## Acknowledgments

- Discogs for the comprehensive music metadata API
- PyQt6 for the GUI framework
- mutagen library for audio tag support

