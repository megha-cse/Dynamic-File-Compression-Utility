"""Train an optional Zstandard dictionary from text samples."""
from pathlib import Path
import random

def train_dict(glob_pattern: str = "samples/*.log", dict_size: int = 112 * 1024) -> str:
    import zstandard as zstd
    paths = list(Path(".").glob(glob_pattern))
    samples = []
    for path in paths:
        data = path.read_bytes()
        if len(data) >= 256:
            step = max(256, len(data) // 50)
            samples.extend(data[i:i + 4096] for i in range(0, len(data), step) if len(data[i:i + 4096]) >= 256)
    if len(samples) < 2:
        raise ValueError("Need at least two sample chunks. Add multiple .log or .txt files matching --glob.")
    dictionary = zstd.train_dictionary(dict_size, samples)
    dict_name = f"zstd_{dict_size}_{len(paths)}.dict"
    Path(dict_name).write_bytes(dictionary.as_bytes())
    return dict_name
