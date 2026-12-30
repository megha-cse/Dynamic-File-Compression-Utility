"""Zstandard dictionary training with logging."""

from pathlib import Path
import glob

import zstandard as zstd

from logger import logger


def train_dict(
    pattern: str = "samples/*.log",
    size: int = 1024,
    output: str = "zstd_1024_1.dict"
) -> str:

    try:
        files = glob.glob(pattern)
        samples = []

        for filename in files:
            path = Path(filename)

            if not path.is_file():
                continue

            data = path.read_bytes()

            if not data:
                continue

            # Split files into smaller training samples.
            chunk_size = 4096

            for start in range(0, len(data), chunk_size):
                chunk = data[start:start + chunk_size]

                if chunk:
                    samples.append(chunk)

        if len(samples) < 8:
            raise ValueError(
                "Insufficient training samples. "
                "Provide more training data."
            )

        total_size = sum(len(sample) for sample in samples)

        if total_size < size * 8:
            raise ValueError(
                "Insufficient training data for the requested "
                "dictionary size. Add more sample files."
            )

        dictionary = zstd.train_dictionary(size, samples)

        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(dictionary.as_bytes())

        logger.info(
            "Dictionary training completed | samples=%s | "
            "source_bytes=%s | dictionary_size=%s | output=%s",
            len(samples),
            total_size,
            size,
            output_path
        )

        return str(output_path)

    except Exception:
        logger.exception(
            "Dictionary training failed | pattern=%s",
            pattern
        )
        raise
