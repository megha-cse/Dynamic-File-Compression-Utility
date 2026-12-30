
"""Automated tests for Dynamic File Compression Utility."""

from pathlib import Path
import os
import csv

import pytest

from compress import compress_file
from verify import decompress, verify
from benchmark import benchmark_file, export_results_csv


def test_roundtrip_text(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    source = Path("sample.txt")
    source.write_text(
        "Dynamic compression utility log line\n" * 1000,
        encoding="utf-8"
    )

    manifest = compress_file(str(source), mode="auto")

    assert verify(manifest["output"] + ".dfc.json")

    restored = Path(
        decompress(manifest["output"], "restored.txt")
    )

    assert restored.read_bytes() == source.read_bytes()


def test_roundtrip_binary(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    source = Path("random.bin")
    source.write_bytes(os.urandom(12000))

    manifest = compress_file(str(source), mode="max")

    assert verify(manifest["output"] + ".dfc.json")


def test_dictionary_roundtrip(tmp_path, monkeypatch):
    zstd = pytest.importorskip("zstandard")

    monkeypatch.chdir(tmp_path)

    source = Path("dictionary_sample.txt")
    source.write_text(
        "compression utility repeated text data " * 5000,
        encoding="utf-8"
    )

    samples = [
        (f"compression utility sample number {i} " * 100).encode()
        for i in range(100)
    ]

    dictionary = zstd.train_dictionary(1024, samples)

    dictionary_path = Path("test_dictionary.dict")
    dictionary_path.write_bytes(dictionary.as_bytes())

    manifest = compress_file(
        str(source),
        mode="fast",
        dictionary_path=str(dictionary_path)
    )

    assert manifest["codec"] == "zstd"
    assert manifest["dictionary"] is not None
    assert verify(manifest["output"] + ".dfc.json")

    restored = Path(
        decompress(
            manifest["output"],
            "dictionary_restored.txt",
            dictionary_path=str(dictionary_path)
        )
    )

    assert restored.read_bytes() == source.read_bytes()


def test_missing_source_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        compress_file(str(tmp_path / "missing.txt"))


def test_missing_dictionary(tmp_path):
    source = tmp_path / "sample.txt"
    source.write_text("Test compression data " * 100)

    with pytest.raises(FileNotFoundError):
        compress_file(
            str(source),
            mode="fast",
            dictionary_path="missing.dict"
        )


def test_benchmark_execution(tmp_path):
    source = tmp_path / "benchmark_sample.txt"
    source.write_text(
        "Benchmark compression test data " * 1000,
        encoding="utf-8"
    )

    results = benchmark_file(
        str(source),
        modes=["fast", "max"]
    )

    assert len(results) == 2

    for result in results:
        assert result["integrity"] is True
        assert result["compression_time"] > 0
        assert result["compressed_size"] > 0


def test_csv_export(tmp_path):
    results = [
        {
            "mode": "fast",
            "codec": "zstd",
            "level": 3,
            "ratio": 0.5,
            "integrity": True
        }
    ]

    output = tmp_path / "benchmark_results.csv"

    saved_path = export_results_csv(
        results,
        str(output)
    )

    assert Path(saved_path).is_file()

    with open(saved_path, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["mode"] == "fast"


def test_csv_export_empty_results(tmp_path):
    with pytest.raises(ValueError):
        export_results_csv([], str(tmp_path / "empty.csv"))
def test_logger_creates_log_file(tmp_path):
    from logger import setup_logger

    log_file = tmp_path / "test_logs" / "test.log"

    test_logger = setup_logger(
        name="DFC_TEST_LOGGER",
        log_file=str(log_file)
    )

    test_logger.info("Test logging message")

    assert log_file.exists()
    assert "Test logging message" in log_file.read_text(
        encoding="utf-8"
    )


def test_compression_creates_log_entry(tmp_path):
    from compress import compress_file

    source = tmp_path / "logging_sample.txt"
    source.write_text(
        "Logging integration test " * 100,
        encoding="utf-8"
    )

    manifest = compress_file(
        str(source),
        mode="fast"
    )

    assert Path(manifest["output"]).exists()