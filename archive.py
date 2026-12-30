"""Create a tar.zst archive from a folder."""
from pathlib import Path
import tarfile

def compress_folder(folder: str, dst: str | None = None, level: int = 8) -> str:
    import zstandard as zstd
    root = Path(folder)
    if not root.is_dir():
        raise NotADirectoryError(folder)
    output = Path(dst) if dst else Path(root.name + ".tar.zst")
    compressor = zstd.ZstdCompressor(level=level)
    with output.open("wb") as raw:
        with compressor.stream_writer(raw, closefd=False) as compressed:
            with tarfile.open(fileobj=compressed, mode="w|") as archive:
                archive.add(root, arcname=root.name)
    return str(output)
