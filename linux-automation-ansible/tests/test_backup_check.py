import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from backup_check import CRITICAL, OK, UNKNOWN, WARNING, check_backups


def make_file(folder: Path, name: str, size: int, age_hours: float) -> Path:
    path = folder / name
    path.write_bytes(b"x" * size)
    mtime = time.time() - age_hours * 3600
    os.utime(path, (mtime, mtime))
    return path


def test_missing_folder_is_unknown(tmp_path):
    assert check_backups(tmp_path / "nope", "*", 26, 0).code == UNKNOWN


def test_no_backups_is_critical(tmp_path):
    assert check_backups(tmp_path, "*.gz", 26, 0).code == CRITICAL


def test_recent_backup_is_ok(tmp_path):
    make_file(tmp_path, "db.sql.gz", 2 * 1024 * 1024, age_hours=2)
    assert check_backups(tmp_path, "*.gz", 26, 1).code == OK


def test_old_backup_is_critical(tmp_path):
    make_file(tmp_path, "db.sql.gz", 2 * 1024 * 1024, age_hours=48)
    assert check_backups(tmp_path, "*.gz", 26, 1).code == CRITICAL


def test_small_backup_is_warning(tmp_path):
    make_file(tmp_path, "db.sql.gz", 10, age_hours=1)
    assert check_backups(tmp_path, "*.gz", 26, 1).code == WARNING


def test_uses_newest_file(tmp_path):
    make_file(tmp_path, "old.sql.gz", 2 * 1024 * 1024, age_hours=72)
    make_file(tmp_path, "new.sql.gz", 2 * 1024 * 1024, age_hours=1)
    result = check_backups(tmp_path, "*.gz", 26, 1)
    assert result.code == OK and "new.sql.gz" in result.message
