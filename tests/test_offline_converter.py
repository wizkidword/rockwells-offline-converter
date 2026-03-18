import os
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import offline_converter as oc


def test_convert_file_missing_path():
    assert oc.convert_file("") == "Error: No file selected"


def test_convert_file_nonexistent():
    assert oc.convert_file("/definitely/missing.txt", delay_seconds=0) == "Error: File doesn't exist"


def test_convert_file_success(tmp_path):
    f = tmp_path / "sample.txt"
    f.write_text("hello", encoding="utf-8")

    result = oc.convert_file(str(f), delay_seconds=0)

    assert result == "Converted: sample.txt"


def test_convert_file_handles_sleep_exception(monkeypatch, tmp_path):
    f = tmp_path / "sample.txt"
    f.write_text("hello", encoding="utf-8")

    def boom(_):
        raise RuntimeError("sleep failed")

    monkeypatch.setattr(oc.time, "sleep", boom)

    result = oc.convert_file(str(f), delay_seconds=1)

    assert result.startswith("Error:")
    assert "sleep failed" in result
