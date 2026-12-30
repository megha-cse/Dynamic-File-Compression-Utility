
"""Performance benchmarking for Dynamic File Compression Utility."""

import csv
import time
import tempfile
from pathlib import Path

from compress import compress_file
from verify import decompress, sha256_file
from strategy import choose_strategy


EXTENSIONS = {
    "zstd": ".zst",
    "gzip": ".gz",
    "bz2": ".bz2",
    "lzma": ".xz",
    "brotli": ".br",
    "store": ".store",
}


def benchmark_file(path: str, modes=None) -> list[dict]:
    """Benchmark compression and decompression for selected modes."""

    source = Path(path)

    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

    if modes is None:
        modes = ["fast", "balanced", "max", "auto"]

    original_size = source.stat().st_size
    original_mb = original_size / (1024 * 1024)
    results = []

    with tempfile.TemporaryDirectory() as temp_dir:
        for mode in modes:
            plan = choose_strategy(str(source), mode)
            extension = EXTENSIONS[plan.codec]

            compressed = Path(temp_dir) / (
                f"{mode}_compressed{extension}"
            )
            restored = Path(temp_dir) / f"{mode}_restored"

            start = time.perf_counter()

            manifest = compress_file(
                str(source),
                dst=str(compressed),
                mode=mode
            )

            compression_time = time.perf_counter() - start
            compressed_size = compressed.stat().st_size

            start = time.perf_counter()

            decompress(
                str(compressed),
                dst=str(restored)
            )

            decompression_time = time.perf_counter() - start

            integrity_ok = (
                sha256_file(str(source))
                == sha256_file(str(restored))
            )

            compression_ratio = (
                compressed_size / original_size
                if original_size else 0
            )

            compression_speed = (
                original_mb / compression_time
                if compression_time > 0 else 0
            )

            decompression_speed = (
                original_mb / decompression_time
                if decompression_time > 0 else 0
            )

            results.append({
                "mode": mode,
                "codec": manifest["codec"],
                "level": manifest["level"],
                "original_size": original_size,
                "compressed_size": compressed_size,
                "ratio": compression_ratio,
                "compression_time": compression_time,
                "decompression_time": decompression_time,
                "compression_speed": compression_speed,
                "decompression_speed": decompression_speed,
                "integrity": integrity_ok,
            })

    return results


def print_results(results: list[dict]) -> None:
    """Display benchmark results in a readable table."""

    print("\nDYNAMIC FILE COMPRESSION - BENCHMARK RESULTS")
    print("=" * 112)

    print(
        f"{'Mode':<11}"
        f"{'Codec':<10}"
        f"{'Level':<8}"
        f"{'Size (KB)':<13}"
        f"{'Ratio':<10}"
        f"{'Comp (s)':<12}"
        f"{'Decomp (s)':<13}"
        f"{'Comp MB/s':<12}"
        f"{'Integrity':<10}"
    )

    print("-" * 112)

    for item in results:
        print(
            f"{item['mode']:<11}"
            f"{item['codec']:<10}"
            f"{item['level']:<8}"
            f"{item['compressed_size'] / 1024:<13.2f}"
            f"{item['ratio']:<10.4f}"
            f"{item['compression_time']:<12.4f}"
            f"{item['decompression_time']:<13.4f}"
            f"{item['compression_speed']:<12.2f}"
            f"{'PASS' if item['integrity'] else 'FAIL':<10}"
        )

    print("=" * 112)
    print("Benchmark completed.")


def export_results_csv(
    results: list[dict],
    output: str = "benchmark_results.csv"
) -> str:
    """Export benchmark results to a CSV file."""

    if not results:
        raise ValueError("No benchmark results to export.")

    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    return str(output_path.resolve())
