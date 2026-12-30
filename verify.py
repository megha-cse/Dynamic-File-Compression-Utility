"""Decompression and SHA-256 verification."""
from __future__ import annotations
import bz2, gzip, hashlib, json, lzma, shutil
from pathlib import Path

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def decompress(src: str, dst: str | None = None) -> str:
    source = Path(src)
    if not source.is_file():
        raise FileNotFoundError(src)
    name = source.name
    if name.endswith(".zst"):
        import zstandard as zstd
        output = Path(dst) if dst else Path(str(source)[:-4])
        with source.open("rb") as fi, output.open("wb") as fo:
            with zstd.ZstdDecompressor().stream_reader(fi) as reader:
                shutil.copyfileobj(reader, fo, length=1024 * 1024)
    elif name.endswith(".br"):
        import brotli
        output = Path(dst) if dst else Path(str(source)[:-3])
        output.write_bytes(brotli.decompress(source.read_bytes()))
    elif name.endswith(".gz"):
        output = Path(dst) if dst else Path(str(source)[:-3])
        with gzip.open(source, "rb") as fi, output.open("wb") as fo:
            shutil.copyfileobj(fi, fo)
    elif name.endswith(".bz2"):
        output = Path(dst) if dst else Path(str(source)[:-4])
        with bz2.open(source, "rb") as fi, output.open("wb") as fo:
            shutil.copyfileobj(fi, fo)
    elif name.endswith(".xz"):
        output = Path(dst) if dst else Path(str(source)[:-3])
        with lzma.open(source, "rb") as fi, output.open("wb") as fo:
            shutil.copyfileobj(fi, fo)
    elif name.endswith(".store"):
        output = Path(dst) if dst else Path(str(source)[:-6])
        shutil.copy2(source, output)
    else:
        raise ValueError(f"Unsupported compressed extension: {source.suffix}")
    return str(output)

def verify(manifest_path: str) -> bool:
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    output = manifest["output"]
    temp = output + ".verify.tmp"
    try:
        decompress(output, temp)
        return sha256_file(temp) == manifest["sha256"]
    finally:
        Path(temp).unlink(missing_ok=True)
