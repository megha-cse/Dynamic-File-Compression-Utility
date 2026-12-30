"""Streaming compression and manifest creation."""
from __future__ import annotations
import bz2, gzip, hashlib, json, lzma, os, shutil
from pathlib import Path
from strategy import choose_strategy

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def _manifest(src: str, dst: str, plan, original_hash: str) -> dict:
    manifest = {
        "source": str(Path(src).resolve()),
        "output": str(Path(dst).resolve()),
        "codec": plan.codec,
        "level": plan.level,
        "chunk": plan.chunk,
        "dict_id": plan.dict_id,
        "sha256": original_hash,
        "orig_bytes": Path(src).stat().st_size,
        "out_bytes": Path(dst).stat().st_size,
    }
    Path(dst + ".dfc.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest

def compress_file(src: str, dst: str | None = None, mode: str = "auto") -> dict:
    source = Path(src)
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {src}")
    plan = choose_strategy(str(source), mode)
    original_hash = sha256_file(str(source))
    if plan.store:
        output = Path(dst) if dst else Path(str(source) + ".store")
        if source.resolve() != output.resolve():
            shutil.copy2(source, output)
        return _manifest(str(source), str(output), plan, original_hash)

    suffix = {"zstd": ".zst", "brotli": ".br", "gzip": ".gz", "bz2": ".bz2", "lzma": ".xz"}[plan.codec]
    output = Path(dst) if dst else Path(str(source) + suffix)
    output.parent.mkdir(parents=True, exist_ok=True)

    if plan.codec == "zstd":
        import zstandard as zstd
        compressor = zstd.ZstdCompressor(level=plan.level)
        with source.open("rb") as fi, output.open("wb") as fo:
            with compressor.stream_writer(fo, closefd=False) as writer:
                for chunk in iter(lambda: fi.read(plan.chunk), b""):
                    writer.write(chunk)
    elif plan.codec == "brotli":
        import brotli
        encoder = brotli.Compressor(quality=plan.level)
        with source.open("rb") as fi, output.open("wb") as fo:
            for chunk in iter(lambda: fi.read(plan.chunk), b""):
                fo.write(encoder.process(chunk))
            fo.write(encoder.finish())
    elif plan.codec == "gzip":
        with source.open("rb") as fi, gzip.open(output, "wb", compresslevel=plan.level) as fo:
            shutil.copyfileobj(fi, fo, length=plan.chunk)
    elif plan.codec == "bz2":
        with source.open("rb") as fi, bz2.open(output, "wb", compresslevel=min(9, plan.level)) as fo:
            shutil.copyfileobj(fi, fo, length=plan.chunk)
    elif plan.codec == "lzma":
        with source.open("rb") as fi, lzma.open(output, "wb", preset=min(9, plan.level)) as fo:
            shutil.copyfileobj(fi, fo, length=plan.chunk)
    return _manifest(str(source), str(output), plan, original_hash)
