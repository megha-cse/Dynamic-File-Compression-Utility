
"""Decompression and SHA-256 verification with logging."""

from __future__ import annotations

import bz2
import gzip
import hashlib
import json
import lzma
import shutil
from pathlib import Path

from logger import logger


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def decompress(
    src: str,
    dst: str | None = None,
    dictionary_path: str | None = None
) -> str:

    try:
        source = Path(src)

        if not source.is_file():
            raise FileNotFoundError(
                f"Compressed file not found: {src}"
            )

        name = source.name

        if name.endswith(".zst"):
            import zstandard as zstd

            output = Path(dst) if dst else Path(str(source)[:-4])

            if dictionary_path:
                dictionary = Path(dictionary_path)

                if not dictionary.is_file():
                    raise FileNotFoundError(
                        f"Dictionary not found: {dictionary_path}"
                    )

                zdict = zstd.ZstdCompressionDict(
                    dictionary.read_bytes()
                )

                decompressor = zstd.ZstdDecompressor(
                    dict_data=zdict
                )
            else:
                decompressor = zstd.ZstdDecompressor()

            output.parent.mkdir(parents=True, exist_ok=True)

            with source.open("rb") as input_file:
                with output.open("wb") as output_file:
                    with decompressor.stream_reader(
                        input_file
                    ) as reader:
                        shutil.copyfileobj(
                            reader,
                            output_file,
                            length=1024 * 1024
                        )

        elif name.endswith(".br"):
            import brotli

            output = Path(dst) if dst else Path(str(source)[:-3])
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(
                brotli.decompress(source.read_bytes())
            )

        elif name.endswith(".gz"):
            output = Path(dst) if dst else Path(str(source)[:-3])
            output.parent.mkdir(parents=True, exist_ok=True)

            with gzip.open(source, "rb") as input_file:
                with output.open("wb") as output_file:
                    shutil.copyfileobj(input_file, output_file)

        elif name.endswith(".bz2"):
            output = Path(dst) if dst else Path(str(source)[:-4])
            output.parent.mkdir(parents=True, exist_ok=True)

            with bz2.open(source, "rb") as input_file:
                with output.open("wb") as output_file:
                    shutil.copyfileobj(input_file, output_file)

        elif name.endswith(".xz"):
            output = Path(dst) if dst else Path(str(source)[:-3])
            output.parent.mkdir(parents=True, exist_ok=True)

            with lzma.open(source, "rb") as input_file:
                with output.open("wb") as output_file:
                    shutil.copyfileobj(input_file, output_file)

        elif name.endswith(".store"):
            output = Path(dst) if dst else Path(str(source)[:-6])
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, output)

        else:
            raise ValueError(
                f"Unsupported compressed extension: {source.suffix}"
            )

        logger.info(
            "Decompression completed | source=%s | output=%s",
            source,
            output
        )

        return str(output)

    except Exception:
        logger.exception(
            "Decompression failed | source=%s",
            src
        )
        raise


def verify(manifest_path: str) -> bool:
    manifest_file = Path(manifest_path)

    if not manifest_file.is_file():
        raise FileNotFoundError(
            f"Manifest not found: {manifest_path}"
        )

    manifest = json.loads(
        manifest_file.read_text(encoding="utf-8")
    )

    output = manifest["output"]
    expected_hash = manifest["sha256"]
    dictionary_path = manifest.get("dictionary")

    temp = output + ".verify.tmp"

    try:
        decompress(
            output,
            temp,
            dictionary_path=dictionary_path
        )

        actual_hash = sha256_file(temp)
        result = actual_hash == expected_hash

        if result:
            logger.info(
                "Integrity verification PASSED | file=%s",
                output
            )
        else:
            logger.error(
                "Integrity verification FAILED | file=%s",
                output
            )

        return result

    except Exception:
        logger.exception(
            "Integrity verification error | manifest=%s",
            manifest_path
        )
        raise

    finally:
        Path(temp).unlink(missing_ok=True)
