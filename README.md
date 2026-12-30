# Dynamic File Compression Utility

A Python command-line utility that detects file characteristics and selects a suitable lossless compression codec. It supports streaming compression, decompression, SHA-256 verification, optional Zstandard dictionary training, and folder archiving.

## Features
- Automatic, fast, balanced, and maximum compression modes
- gzip, bz2, LZMA/XZ, Zstandard and Brotli support
- Stores already-compressed media instead of needlessly recompressing it
- Chunked streaming for supported codecs
- JSON `.dfc.json` manifests with codec, sizes and SHA-256 checksum
- Decompression and integrity verification
- Optional Zstandard dictionary training
- Folder archive mode (`tar.zst`)

## Setup (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Usage
```powershell
python cli.py compress samples\sample.txt --mode auto
python cli.py compress samples\sample.txt --mode fast
python cli.py compress samples\sample.txt --mode max
python cli.py decompress samples\sample.txt.zst
python cli.py verify samples\sample.txt.zst.dfc.json
python -m pytest -v
```

The actual compressed extension depends on the selected codec. Check the CLI output for the exact output and manifest paths.

## Notes
- Zstandard and Brotli are optional third-party codecs installed through `requirements.txt`.
- The current implementation uses streaming for gzip, bz2, LZMA and Zstandard. Brotli's Python API in this implementation buffers decompressed input for its simple one-shot decompression path.
- Dictionary training is an optional utility; the standard automatic compression path does not yet apply the trained dictionary.
- Parallel independent-frame compression and cloud storage integrations are future extensions, not implemented features.
