"""Basic tests for compression and round-trip verification."""
from pathlib import Path
import os
import pytest
from compress import compress_file
from verify import decompress, verify

def test_roundtrip_text(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    source = Path("sample.txt")
    source.write_text("Dynamic compression utility log line\n" * 1000, encoding="utf-8")
    manifest = compress_file(str(source), mode="auto")
    assert verify(manifest["output"] + ".dfc.json")
    restored = Path(decompress(manifest["output"], "restored.txt"))
    assert restored.read_bytes() == source.read_bytes()

def test_roundtrip_binary(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    source = Path("random.bin")
    source.write_bytes(os.urandom(12000))
    manifest = compress_file(str(source), mode="max")
    assert verify(manifest["output"] + ".dfc.json")
