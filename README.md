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

# Dynamic File Compression Utility (DFC)

A Python-based adaptive file compression utility that analyzes file characteristics and selects suitable lossless compression algorithms. DFC supports multiple compression codecs, streaming operations, dictionary training, integrity verification, benchmarking, and folder archiving.

## Features

- Adaptive compression modes: Auto, Fast, Balanced, and Maximum.
- Multiple codecs: Zstandard, Brotli, gzip, bz2, and LZMA/XZ.
- Intelligent file-type detection and compression strategy selection.
- Avoids unnecessary recompression of already-compressed files.
- Streaming compression and decompression support.
- SHA-256 based file integrity verification.
- JSON compression manifests containing codec and file metadata.
- Optional Zstandard dictionary training and dictionary-based compression.
- Folder archiving with Zstandard compression.
- Performance benchmarking across compression modes.
- CSV export of benchmark results.
- Application logging for important operations.
- Automated tests using pytest.

## Technology Stack

- Python
- Zstandard
- Brotli
- gzip, bz2, LZMA
- pytest
- JSON and CSV

## Installation

### Windows PowerShell

```powershell
git clone https://github.com/megha-cse/Dynamic-File-Compression-Utility.git
cd Dynamic-File-Compression-Utility

python -m venv venv
.\venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

## Usage

### 1. Compress a file

```powershell
python cli.py compress samples\sample.txt --mode auto
python cli.py compress samples\sample.txt --mode fast
python cli.py compress samples\sample.txt --mode balanced
python cli.py compress samples\sample.txt --mode max
```

### 2. Decompress a file

```powershell
python cli.py decompress samples\sample.txt.zst
```

### 3. Verify file integrity

```powershell
python cli.py verify samples\sample.txt.zst.dfc.json
```

### 4. Train a Zstandard dictionary

```powershell
python cli.py train-dict --glob "samples/*.txt" --size 1024
```

### 5. Compress using a trained dictionary

```powershell
python cli.py compress samples\sample.txt --mode fast --dictionary zstd_1024_1.dict
```

### 6. Benchmark compression performance

```powershell
python cli.py benchmark samples\sample.txt
```

Benchmark results can be exported to CSV for further analysis.

### 7. Archive a folder

```powershell
python cli.py archive . --output project_backup.tar.zst
```

### 8. Run automated tests

```powershell
python -m pytest -v
```

## Logging

Application logs are stored in:

```text
logs/dfc.log
```

## Project Structure

```text
Dynamic-File-Compression-Utility/
│
├── cli.py
├── compress.py
├── verify.py
├── detector.py
├── strategy.py
├── dict_train.py
├── benchmark.py
├── archive.py
├── logger.py
├── test_dfc.py
├── requirements.txt
├── README.md
├── samples/
├── logs/
└── assets/
```

## Future Enhancements

- Parallel compression using independent frames.
- Cloud storage integration.
- Advanced compression analytics.
- Additional compression algorithms.

## License

Add an appropriate open-source license before distributing the project.
## Benchmark Results

The following benchmark compares Fast, Balanced, Maximum, and Auto compression modes.

![DFC Benchmark Results](screenshots/DFC.png)