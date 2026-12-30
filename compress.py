
"""Streaming compression and manifest creation with logging."""

from __future__ import annotations

import bz2
import gzip
import hashlib
import json
import lzma
import shutil
from pathlib import Path

from strategy import choose_strategy
from logger import logger


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def _manifest(src, dst, plan, original_hash, dictionary=None):
    manifest = {
        "source": str(Path(src).resolve()),
        "output": str(Path(dst).resolve()),
        "codec": plan.codec,
        "level": plan.level,
        "chunk": plan.chunk,
        "dict_id": plan.dict_id,
        "dictionary": dictionary,
        "sha256": original_hash,
        "orig_bytes": Path(src).stat().st_size,
        "out_bytes": Path(dst).stat().st_size,
    }

    manifest_path = Path(str(dst) + ".dfc.json")
    manifest_path.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8"
    )

    return manifest


def compress_file(
    src: str,
    dst: str | None = None,
    mode: str = "auto",
    dictionary_path: str | None = None
) -> dict:

    try:
        source = Path(src)

        if not source.is_file():
            raise FileNotFoundError(
                f"Input file not found: {src}"
            )

        plan = choose_strategy(str(source), mode)
        original_hash = sha256_file(str(source))

        if dictionary_path:
            dictionary = Path(dictionary_path)

            if not dictionary.is_file():
                raise FileNotFoundError(
                    f"Dictionary not found: {dictionary_path}"
                )

            if plan.codec != "zstd":
                raise ValueError(
                    "Dictionary compression requires Zstandard. "
                    "Use fast or balanced mode."
                )

            dictionary_bytes = dictionary.read_bytes()
            plan.dict_id = dictionary.name
        else:
            dictionary = None
            dictionary_bytes = None

        if plan.store:
            output = Path(dst) if dst else Path(
                str(source) + ".store"
            )
            output.parent.mkdir(parents=True, exist_ok=True)

            if source.resolve() != output.resolve():
                shutil.copy2(source, output)

            manifest = _manifest(
                source, output, plan, original_hash
            )

            logger.info(
                "Compression completed | source=%s | codec=store",
                source
            )

            return manifest

        suffixes = {
            "zstd": ".zst",
            "brotli": ".br",
            "gzip": ".gz",
            "bz2": ".bz2",
            "lzma": ".xz"
        }

        output = Path(dst) if dst else Path(
            str(source) + suffixes[plan.codec]
        )
        output.parent.mkdir(parents=True, exist_ok=True)

        if plan.codec == "zstd":
            import zstandard as zstd

            if dictionary_bytes:
                zdict = zstd.ZstdCompressionDict(
                    dictionary_bytes
                )
                compressor = zstd.ZstdCompressor(
                    level=plan.level,
                    dict_data=zdict
                )
            else:
                compressor = zstd.ZstdCompressor(
                    level=plan.level
                )

            with source.open("rb") as input_file:
                with output.open("wb") as output_file:
                    with compressor.stream_writer(
                        output_file,
                        closefd=False
                    ) as writer:
                        for chunk in iter(
                            lambda: input_file.read(plan.chunk), b""
                        ):
                            writer.write(chunk)

        elif plan.codec == "brotli":
            import brotli

            encoder = brotli.Compressor(
                quality=plan.level
            )

            with source.open("rb") as input_file:
                with output.open("wb") as output_file:
                    for chunk in iter(
                        lambda: input_file.read(plan.chunk), b""
                    ):
                        output_file.write(
                            encoder.process(chunk)
                        )

                    output_file.write(encoder.finish())

        elif plan.codec == "gzip":
            with source.open("rb") as input_file:
                with gzip.open(
                    output, "wb",
                    compresslevel=plan.level
                ) as output_file:
                    shutil.copyfileobj(
                        input_file,
                        output_file,
                        length=plan.chunk
                    )

        elif plan.codec == "bz2":
            with source.open("rb") as input_file:
                with bz2.open(
                    output, "wb",
                    compresslevel=min(9, plan.level)
                ) as output_file:
                    shutil.copyfileobj(
                        input_file,
                        output_file,
                        length=plan.chunk
                    )

        elif plan.codec == "lzma":
            with source.open("rb") as input_file:
                with lzma.open(
                    output, "wb",
                    preset=min(9, plan.level)
                ) as output_file:
                    shutil.copyfileobj(
                        input_file,
                        output_file,
                        length=plan.chunk
                    )

        manifest = _manifest(
            source,
            output,
            plan,
            original_hash,
            str(dictionary.resolve()) if dictionary else None
        )

        logger.info(
            "Compression completed | source=%s | output=%s | "
            "codec=%s | original_bytes=%s | compressed_bytes=%s",
            source,
            output,
            plan.codec,
            manifest["orig_bytes"],
            manifest["out_bytes"]
        )

        return manifest

    except Exception:
        logger.exception(
            "Compression failed | source=%s",
            src
        )
        raise
