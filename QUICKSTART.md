# QUICK START - Metadata Tagger

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
cd c:\Users\EcoG\PycharmProjects\MetadataTagger
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python main.py
```

### Step 3: Tag Your Music
1. Click **"Browse..."** → Select a folder with audio files
2. Confirm the artist and album information
3. Select the album from Discogs search results
4. Done! Your files are now tagged

---

## 📁 Organize Your Files Like This

```
MyMusic/
├── Pink Floyd/
│   ├── The Wall/
│   │   ├── 01 - In The Flesh.mp3
│   │   ├── 02 - The Thin Ice.mp3
│   │   └── ...more tracks...
│   └── Dark Side of the Moon/
│       └── ...
└── The Beatles/
    ├── Abbey Road/
    │   └── ...
    └── ...
```

The app extracts:
- **Artist** = Folder name (Pink Floyd)
- **Album** = Subfolder name (The Wall)

---

## 🎵 Supported Formats

- MP3
- FLAC
- M4A / AAC
- WAV
- OGG Vorbis

---

## 🧪 Test Individual Components

**Scan a folder**:
```bash
python tagger.py scan "C:\Music\MyFolder"
```

**Search Discogs**:
```bash
python tagger.py search "Pink Floyd" "The Wall"
```

**Get album metadata**:
```bash
python tagger.py metadata 12345
```

---

## 📚 Documentation

- **readme.md** - Full documentation
- **SETUP_GUIDE.md** - Detailed installation & usage
- **ARCHITECTURE.md** - Technical details (developers)
- **requirements.txt** - Python dependencies

---

## ✨ What Gets Tagged

✅ Track Title  
✅ Album Name  
✅ Artist Name  
✅ Track Number  
✅ Release Year  
✅ Genre  
✅ Album Artwork  

---

## ❓ Need Help?

### Application won't start
- Check: `python --version` (needs 3.8+)
- Run: `pip install -r requirements.txt`

### No files found
- Check file extensions (.mp3, .flac, etc.)
- Ensure folder has audio files
- Try a different folder

### Discogs search failed
- Check internet connection
- Try different artist/album name
- Check Discogs.com manually

### Can't write tags
- Close any programs using the audio files
- Check file permissions
- Try a different file

---

## 🔧 Project Structure

```
MetadataTagger/
├── main.py              # Start here: python main.py
├── gui.py               # PyQt6 GUI
├── discogs_api.py       # Discogs integration
├── audio_metadata.py    # Tag reading/writing
├── file_scanner.py      # File discovery
├── tagger.py            # Testing utility
├── requirements.txt     # Python packages
└── Documentation
    ├── readme.md
    ├── SETUP_GUIDE.md
    └── ARCHITECTURE.md
```

---

## 💡 Pro Tips

1. **Test first**: Use `tagger.py` to test components
2. **Small batches**: Tag 5-10 albums at a time
3. **Internet needed**: For Discogs lookups
4. **Verify results**: Check that tags were written correctly
5. **Backups**: Always backup music before tagging

---

## 🌟 Features

✨ **Smart Metadata Extraction**  
Automatically detects artist/album from folder names

✨ **Fuzzy Matching**  
Matches local files to Discogs tracks even with different names

✨ **Album Artwork**  
Automatically downloads and embeds cover art

✨ **Error Recovery**  
If search fails, retry with different information

✨ **Batch Processing**  
Process multiple albums in one session

✨ **Cross-Platform**  
Works on Windows, macOS, and Linux

---

## 📞 Contact

For issues: ecog@outlook.de

---

**Version**: 0.9  
**Status**: ✅ Ready to Use  
**Last Updated**: May 2026
