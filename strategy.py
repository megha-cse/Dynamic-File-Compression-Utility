"""Choose a codec and settings based on file content."""
from dataclasses import dataclass
from detector import magic_type, sample_stats, guess_mime

@dataclass
class Plan:
    codec: str
    level: int
    chunk: int = 1024 * 1024
    threads: int = 0
    store: bool = False
    dict_id: str | None = None

def choose_strategy(path: str, mode: str = "auto") -> Plan:
    detected = magic_type(path)
    mime = guess_mime(path)
    stats = sample_stats(path)
    already_compressed = detected in {"gzip", "bz2", "xz", "zstd", "jpeg", "png"} or mime.startswith(("image/", "video/"))
    if already_compressed:
        return Plan("store", 0, 0, 0, True)
    if mode == "fast":
        return Plan("zstd", 3) if _has_zstd() else Plan("gzip", 3)
    if mode == "max":
        return Plan("lzma", 7)
    texty = stats["text_ratio"] > 0.70 and stats["entropy"] < 7.7
    if mode == "auto" and (texty or mime in {"application/json", "text/csv", "application/x-ndjson"}):
        return Plan("zstd", 8) if _has_zstd() else Plan("gzip", 6)
    return Plan("zstd", 6) if _has_zstd() else Plan("gzip", 6)

def _has_zstd() -> bool:
    try:
        import zstandard  # noqa: F401
        return True
    except ImportError:
        return False
