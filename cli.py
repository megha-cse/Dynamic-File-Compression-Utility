
"""Command-line interface for Dynamic File Compression Utility."""

import argparse
import time

from compress import compress_file
from verify import verify, decompress
from dict_train import train_dict
from archive import compress_folder
from benchmark import (
    benchmark_file,
    print_results,
    export_results_csv
)


def main():
    parser = argparse.ArgumentParser(
        prog="dfc",
        description="Dynamic File Compression Utility"
    )

    commands = parser.add_subparsers(dest="command")

    comp = commands.add_parser("compress", help="Compress a file")
    comp.add_argument("path")
    comp.add_argument(
        "--mode",
        choices=["auto", "fast", "balanced", "max"],
        default="auto"
    )
    comp.add_argument("--output", "-o")
    comp.add_argument("--dictionary")

    dec = commands.add_parser("decompress", help="Decompress a file")
    dec.add_argument("path")
    dec.add_argument("--output", "-o")
    dec.add_argument("--dictionary")

    ver = commands.add_parser("verify", help="Verify file integrity")
    ver.add_argument("manifest")

    train = commands.add_parser(
        "train-dict",
        help="Train a Zstandard dictionary"
    )
    train.add_argument("--glob", default="samples/*.log")
    train.add_argument("--size", type=int, default=112 * 1024)

    arc = commands.add_parser(
        "archive",
        help="Compress a folder into tar.zst"
    )
    arc.add_argument("folder")
    arc.add_argument("--output", "-o")
    arc.add_argument("--level", type=int, default=8)

    bench = commands.add_parser(
        "benchmark",
        help="Benchmark compression performance"
    )
    bench.add_argument("path")
    bench.add_argument(
        "--modes",
        nargs="+",
        choices=["fast", "balanced", "max", "auto"],
        default=["fast", "balanced", "max", "auto"]
    )
    bench.add_argument(
        "--csv",
        default="benchmark_results.csv",
        help="CSV output filename"
    )

    args = parser.parse_args()

    if args.command == "compress":
        start = time.perf_counter()

        manifest = compress_file(
            args.path,
            args.output,
            args.mode,
            args.dictionary
        )

        ratio = (
            manifest["out_bytes"] / manifest["orig_bytes"]
            if manifest["orig_bytes"] else 0
        )

        print(f"Compression successful: {manifest['output']}")
        print(
            f"Codec: {manifest['codec']} | "
            f"Level: {manifest['level']} | "
            f"Size ratio: {ratio:.3f}"
        )
        print(
            f"Time: {time.perf_counter() - start:.2f} seconds"
        )
        print(f"Manifest: {manifest['output']}.dfc.json")

        if manifest.get("dictionary"):
            print(f"Dictionary: {manifest['dictionary']}")

    elif args.command == "decompress":
        print(
            "Decompressed to: "
            + decompress(
                args.path,
                args.output,
                args.dictionary
            )
        )

    elif args.command == "verify":
        result = verify(args.manifest)
        print(
            "OK: file integrity verified"
            if result else "FAIL: checksum mismatch"
        )

    elif args.command == "train-dict":
        print(
            "Dictionary saved: "
            + train_dict(args.glob, args.size)
        )

    elif args.command == "archive":
        print(
            "Archive created: "
            + compress_folder(
                args.folder,
                args.output,
                args.level
            )
        )

    elif args.command == "benchmark":
        results = benchmark_file(args.path, args.modes)
        print_results(results)

        csv_path = export_results_csv(
            results,
            args.csv
        )

        print(f"\nCSV results exported successfully: {csv_path}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
