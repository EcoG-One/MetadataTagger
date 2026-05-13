# Metadata Tagger - Setup and User Guide

## Quick Start

### Installation

1. **Ensure Python 3.8+ is installed** on your system

2. **Navigate to the project directory**:
   ```bash
   cd c:\Users\EcoG\PycharmProjects\MetadataTagger
   ```

3. **Create and activate virtual environment** (recommended):
   ```bash
   # Create virtual environment
   python -m venv .venv
   
   # Activate it
   .venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

**Start the desktop application**:
```bash
python main.py
```

The PyQt6 GUI window will open. Follow these steps:
1. Click **Browse...** to select a folder with audio files
2. Confirm/edit the artist and album information
3. The app searches Discogs for the album
4. Select the correct release from the results
5. Files are automatically tagged with metadata

## File Organization

For best results, organize your music files like this:

```
MyMusic/
├── Artist Name/
│   ├── Album 1/
│   │   ├── 01 - Track One.mp3
│   │   ├── 02 - Track Two.mp3
│   │   └── 03 - Track Three.mp3
│   └── Album 2/
│       └── tracks...
└── Another Artist/
    └── albums...
```

The app will extract:
- **Artist** from parent folder name
- **Album** from subfolder name

## Testing Individual Components

You can test each module without the GUI:

**Test folder scanning**:
```bash
python tagger.py scan "C:\Users\MyUser\Music"
```
Output shows found audio files with detected artist/album names.

**Test Discogs search**:
```bash
python tagger.py search "Pink Floyd" "The Wall"
```
Output shows matching releases from Discogs.

**Test metadata extraction**:
```bash
python tagger.py metadata 12345
```
(Replace 12345 with actual Discogs release ID)

## Application Workflow

### 1. Folder Selection
- Opens a file browser dialog
- Select any folder containing audio files
- App recursively scans all subfolders

### 2. File Detection & Analysis
- Finds all MP3, FLAC, M4A, WAV, OGG files
- Extracts artist/album from folder structure
- Checks for existing metadata

### 3. User Confirmation
- Dialog shows detected artist and album
- You can edit or confirm the information
- Displays how many files will be tagged

### 4. Discogs Search
- Searches Discogs API for the album
- Shows up to 5 matching releases
- Displays title and year for each

### 5. Release Selection
- Choose the correct release from results
- Or retry search with different information
- Can cancel at any time

### 6. Automatic Tagging
- Downloads album metadata and artwork
- Matches local files to Discogs tracks
- Writes metadata to each file:
  - Track title
  - Album name
  - Artist name
  - Track number
  - Year
  - Genre
  - Album artwork

### 7. Multiple Albums
- If folder has multiple artist/album combinations
- App processes each sequentially
- Progress shown in status area

## Features in Detail

### Smart Artist/Album Detection
The app assumes folder structure: `Artist/Album/Track.mp3`
- Extracts artist from parent folder
- Extracts album from immediate parent folder
- Validates that names are reasonable (not empty, not just numbers)

### Fuzzy Track Matching
When writing metadata:
- Matches local filenames to Discogs track titles
- Uses fuzzy matching (not exact matches required)
- Automatically assigns track numbers

### Album Artwork
- Downloads primary album image from Discogs
- Embeds artwork in audio file metadata
- Fallback to other images if primary unavailable

### Retry on Failure
If no releases found:
1. Dialog offers to retry with different search terms
2. Can edit artist/album and search again
3. Option to skip and continue with next album group
4. Can cancel operation completely

### Rate Limiting
- Discogs API limits requests to 60/minute
- App automatically:
  - Waits when approaching limits
  - Implements exponential backoff on errors
  - Respects API response headers

## Supported Audio Formats

- ✅ MP3 (.mp3)
- ✅ FLAC (.flac)
- ✅ M4A/AAC (.m4a)
- ✅ WAV (.wav)
- ✅ OGG Vorbis (.ogg)

## Troubleshooting

### "No audio files found"
- Check that files have proper extensions (.mp3, .flac, etc.)
- Ensure files are in the selected folder or subfolders
- Verify filenames include extensions

### "Search didn't find the album"
- Try different artist/album spelling
- Check Discogs.com manually to verify album exists
- Artist and album both need reasonable names

### "Could not write tags to file"
- Close any programs accessing the audio file
- Check file permissions (should be writable)
- Verify file format is supported
- Try a different file to verify it's not corrupted

### Application won't start
- Ensure Python 3.8+ is installed
- Verify all dependencies: `pip install -r requirements.txt`
- Check for any error messages in console
- Try reactivating virtual environment

### Discogs search timeouts
- Check internet connection
- Discogs servers may be temporarily unavailable
- Retry the operation

## Project Architecture

### Module Breakdown

**main.py** - Entry point
- Minimal code, delegates to gui.py
- Sets up logging

**gui.py** - PyQt6 GUI
- `MainWindow`: Main application window
- `ConfirmationDialog`: Artist/album confirmation
- `SearchResultDialog`: Release selection
- `RetrySearchDialog`: Retry search criteria
- `TaggingWorker`: Background thread for tagging

**discogs_api.py** - Discogs API Client
- HTTP requests with authentication
- Rate limit handling
- Search functionality
- Release metadata extraction
- Artwork downloading

**audio_metadata.py** - Audio Tag Manager
- Read existing tags
- Write tags to files
- Check metadata completeness
- Fuzzy track matching
- Album art embedding

**file_scanner.py** - File Discovery
- Recursive folder scanning
- Artist/album extraction
- File grouping by album
- Validation of artist/album names

**tagger.py** - Utility Module
- Testing individual components
- CLI interface for debugging
- Doesn't require GUI

## API Configuration

Discogs API credentials configured in `discogs_api.py`:
```python
CONSUMER_KEY = "hMNvxxDDlCjDRaiNBNqu"
CONSUMER_SECRET = "EIhampIcfkyKRGXYEhNEFKqhIXRPTKvA"
USER_AGENT = "MetadataTagger/0.9 (contact: ecog@outlook.de)"
```

These are pre-configured with higher rate limits for authenticated requests.

## Performance Tips

- **Batch Processing**: Tag albums in smaller batches (5-10 albums) rather than entire libraries at once
- **Network Speed**: Affects Discogs API response time
- **File Count**: Tagging 100 files might take 5-10 minutes
- **Disk Speed**: Older drives may be slower for writing tags

## Data Privacy

- Application communicates directly with Discogs API
- No data is stored locally between sessions
- Search queries sent to Discogs servers
- Album artwork images downloaded from Discogs CDN

## Limitations

- Requires internet connection for Discogs searches
- Only searches for exact artist/album combinations
- Manual selection required if multiple releases found
- Album artwork depends on Discogs availability
- Some audio formats may have limited tag support

## Advanced Usage

### Environment Variables (Future Enhancement)
Currently credentials are hardcoded. To make them configurable, edit `discogs_api.py`.

### Custom Filtering (Development)
To modify which files are scanned, edit `AUDIO_EXTENSIONS` in `audio_metadata.py`.

### Logging Level (Development)
To increase logging verbosity, modify `logging.basicConfig()` in `main.py`.

## Support and Issues

For issues:
1. Check the status area in the GUI for error messages
2. Look at console output for detailed error logs
3. Try testing individual components with `tagger.py`
4. Verify audio files are not corrupted
5. Check internet connection
6. Ensure Discogs.com is accessible

## Future Enhancements

Potential improvements:
- ✨ Batch processing UI
- ✨ Configuration file support
- ✨ Search result preview
- ✨ Playlist/collection support
- ✨ Manual tag editing interface
- ✨ Progress tracking/history
- ✨ Discogs API caching

## License

[Your license here]

---

**Version**: 0.9  
**Last Updated**: May 2026  
**Contact**: ecog@outlook.de
