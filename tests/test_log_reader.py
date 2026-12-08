import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from inputs.log_reader import LogReader


def test_skip_existing_events(tmp_path):
    path = tmp_path / "test.log"
    path.write_text("old event\n")

    reader = LogReader(path)

    try:
        assert reader.read_line() is None
    finally:
        reader.close()


def test_read_new_events(tmp_path):
    path = tmp_path / "test.log"
    path.write_text("")

    reader = LogReader(path)

    try:
        reader.read_line()

        with path.open("a") as file:
            file.write("new event\n")

        assert reader.read_line() == "new event\n"
    finally:
        reader.close()


def test_incomplete_line(tmp_path):
    path = tmp_path / "test.log"
    path.write_text("")

    reader = LogReader(path)

    try:
        reader.read_line()

        with path.open("a") as file:
            file.write("partial")

        assert reader.read_line() is None

        with path.open("a") as file:
            file.write(" event\n")

        assert reader.read_line() == "partial event\n"
    finally:
        reader.close()


def test_log_rotation(tmp_path):
    path = tmp_path / "test.log"
    path.write_text("old event\n")

    reader = LogReader(path)

    try:
        reader.read_line()

        path.rename(tmp_path / "test.log.1")
        path.write_text("rotated event\n")

        reader.read_line()

        assert reader.read_line() == "rotated event\n"
    finally:
        reader.close()


def test_log_truncation(tmp_path):
    path = tmp_path / "test.log"
    path.write_text("old event\n")

    reader = LogReader(path)

    try:
        reader.read_line()

        path.write_text("")

        assert reader.read_line() is None

        with path.open("a") as file:
            file.write("truncated event\n")

        assert reader.read_line() == "truncated event\n"
    finally:
        reader.close()

def test_missing_log_file(tmp_path):
    path = tmp_path / "missing.log"
    reader = LogReader(path)

    try:
        assert reader.read_line() is None

        path.write_text("existing event\n")

        assert reader.read_line() is None

        with path.open("a") as file:
            file.write("new event\n")

        assert reader.read_line() == "new event\n"

    finally:
        reader.close()


def test_log_removed_while_open(tmp_path):
    path = tmp_path / "test.log"
    path.write_text("")

    reader = LogReader(path)

    try:
        assert reader.read_line() is None

        path.unlink()

        assert reader.read_line() is None

    finally:
        reader.close()


def test_invalid_utf8(tmp_path):
    path = tmp_path / "test.log"
    path.write_bytes(b"")

    reader = LogReader(path)

    try:
        assert reader.read_line() is None

        with path.open("ab") as file:
            file.write(b"invalid \xff event\n")

        assert reader.read_line() == "invalid \ufffd event\n"

    finally:
        reader.close()
