"""File type and content detector."""
from __future__ import annotations
import mimetypes
from collections import Counter
from pathlib import Path
import math

MAGIC = {
    b"\x1f\x8b": "gzip",
    b"BZh": "bz2",
    b"\xfd7zXZ\x00": "xz",
    b"\x28\xb5\x2f\xfd": "zstd",
    b"\xff\xd8\xff": "jpeg",
    b"\x89PNG\r\n\x1a\n": "png",
    b"RIFF": "riff",
    b"\x00\x00\x00": "binary",
}

def magic_type(path: str) -> str | None:
    with open(path, "rb") as f:
        head = f.read(16)
    for signature, kind in MAGIC.items():
        if head.startswith(signature):
            return kind
    return None

def sample_stats(path: str, n: int = 256 * 1024) -> dict:
    with open(path, "rb") as f:
        buf = f.read(n)
    if not buf:
        return {"entropy": 0.0, "text_ratio": 0.0, "nl": 0}
    counts = Counter(buf)
    total = len(buf)
    entropy = -sum((v / total) * math.log2(v / total) for v in counts.values())
    text_ratio = sum(32 <= b <= 126 or b in (9, 10, 13) for b in buf) / total
    return {"entropy": entropy, "text_ratio": text_ratio, "nl": buf.count(b"\n")}

def guess_mime(path: str) -> str:
    mime, _ = mimetypes.guess_type(path)
    return mime or "application/octet-stream"
