
"""Adaptive compression strategy selection."""

from dataclasses import dataclass
from pathlib import Path

from detector import magic_type, sample_stats, guess_mime


@dataclass
class Plan:
    codec: str
    level: int
    chunk: int = 1024 * 1024
    threads: int = 0
    store: bool = False
    dict_id: str | None = None


def _has_zstd() -> bool:
    try:
        import zstandard
        return True
    except ImportError:
        return False


def _select_codec(preferred: str, level: int) -> Plan:
    """Choose the preferred codec with a safe fallback."""

    if preferred == "zstd" and _has_zstd():
        return Plan("zstd", level)

    if preferred == "brotli":
        try:
            import brotli
            return Plan("brotli", level)
        except ImportError:
            pass

    return Plan("gzip", min(level, 9))


def choose_strategy(path: str, mode: str = "auto") -> Plan:
    """Choose compression settings based on file type and mode."""

    source = Path(path)

    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

    if mode not in {"auto", "fast", "balanced", "max"}:
        raise ValueError(f"Unsupported compression mode: {mode}")

    detected = magic_type(str(source))
    mime = guess_mime(str(source))
    stats = sample_stats(str(source))

    file_size = source.stat().st_size

    # Files already compressed usually gain little from recompression.
    already_compressed = (
        detected in {
            "gzip", "bz2", "xz", "zstd",
            "jpeg", "png", "webp", "mp4"
        }
        or mime.startswith(("image/", "video/", "audio/"))
        or source.suffix.lower() in {
            ".zip", ".rar", ".7z", ".gz", ".bz2",
            ".xz", ".zst", ".jpg", ".jpeg", ".png",
            ".webp", ".mp4", ".mp3", ".pdf"
        }
    )

    if already_compressed:
        return Plan("store", 0, 0, 0, True)

    # Avoid compression overhead for very small files.
    if file_size < 128:
        return Plan("store", 0, 0, 0, True)

    # Fast mode prioritizes speed.
    if mode == "fast":
        return _select_codec("zstd", 3)

    # Balanced mode offers a practical speed/size compromise.
    if mode == "balanced":
        return _select_codec("zstd", 6)

    # Maximum mode prioritizes compression ratio.
    if mode == "max":
        return Plan("lzma", 9)

    # Automatic mode uses content characteristics.
    text_ratio = stats.get("text_ratio", 0)
    entropy = stats.get("entropy", 8)

    text_like = (
        text_ratio > 0.70
        and entropy < 7.7
    )

    structured_text = mime in {
        "application/json",
        "text/csv",
        "application/x-ndjson",
        "text/plain",
        "application/xml"
    }

    if text_like or structured_text:
        return _select_codec("zstd", 8)

    # Default strategy for other compressible files.
    return _select_codec("zstd", 5)
