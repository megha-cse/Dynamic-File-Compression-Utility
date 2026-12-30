"""Command-line interface for Dynamic File Compression Utility."""
import argparse
import time
from compress import compress_file
from verify import verify, decompress
from dict_train import train_dict
from archive import compress_folder

def main():
    parser = argparse.ArgumentParser(prog="dfc", description="Dynamic File Compression Utility")
    commands = parser.add_subparsers(dest="command")
    comp = commands.add_parser("compress", help="Compress a file")
    comp.add_argument("path")
    comp.add_argument("--mode", choices=["auto", "fast", "balanced", "max"], default="auto")
    comp.add_argument("--output", "-o")
    dec = commands.add_parser("decompress", help="Decompress a file")
    dec.add_argument("path")
    dec.add_argument("--output", "-o")
    ver = commands.add_parser("verify", help="Verify a .dfc.json manifest")
    ver.add_argument("manifest")
    train = commands.add_parser("train-dict", help="Train a Zstandard dictionary")
    train.add_argument("--glob", default="samples/*.log")
    train.add_argument("--size", type=int, default=112 * 1024)
    arc = commands.add_parser("archive", help="Compress a folder into tar.zst")
    arc.add_argument("folder")
    arc.add_argument("--output", "-o")
    arc.add_argument("--level", type=int, default=8)
    args = parser.parse_args()

    if args.command == "compress":
        start = time.perf_counter()
        manifest = compress_file(args.path, args.output, args.mode)
        ratio = manifest["out_bytes"] / manifest["orig_bytes"] if manifest["orig_bytes"] else 0
        print(f"Compression successful: {manifest['output']}")
        print(f"Codec: {manifest['codec']} | Level: {manifest['level']} | Size ratio: {ratio:.3f}")
        print(f"Time: {time.perf_counter() - start:.2f} seconds")
        print(f"Manifest: {manifest['output']}.dfc.json")
    elif args.command == "decompress":
        print(f"Decompressed to: {decompress(args.path, args.output)}")
    elif args.command == "verify":
        print("OK: file integrity verified" if verify(args.manifest) else "FAIL: checksum mismatch")
    elif args.command == "train-dict":
        print(f"Dictionary saved: {train_dict(args.glob, args.size)}")
    elif args.command == "archive":
        print(f"Archive created: {compress_folder(args.folder, args.output, args.level)}")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
