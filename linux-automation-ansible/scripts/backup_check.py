#!/usr/bin/env python3
"""backup_check.py - verify that the newest backup in a folder is recent and not empty.

Exit codes follow the Nagios convention: 0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN.

Example:
    ./backup_check.py /var/backups/db --pattern "*.sql.gz" --max-age-hours 26 --min-size-mb 1
"""
from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass
from pathlib import Path

OK, WARNING, CRITICAL, UNKNOWN = 0, 1, 2, 3


@dataclass
class Result:
    code: int
    message: str


def check_backups(folder: Path, pattern: str, max_age_hours: float,
                  min_size_mb: float, now: float | None = None) -> Result:
    """Return the check result for the newest file matching *pattern* in *folder*."""
    if not folder.is_dir():
        return Result(UNKNOWN, f"UNKNOWN - folder {folder} does not exist")

    files = [f for f in folder.glob(pattern) if f.is_file()]
    if not files:
        return Result(CRITICAL, f"CRITICAL - no backup matching '{pattern}' in {folder}")

    newest = max(files, key=lambda f: f.stat().st_mtime)
    now = time.time() if now is None else now
    age_hours = (now - newest.stat().st_mtime) / 3600
    size_mb = newest.stat().st_size / (1024 * 1024)

    if age_hours > max_age_hours:
        return Result(CRITICAL, f"CRITICAL - newest backup {newest.name} is {age_hours:.1f}h old "
                                f"(limit {max_age_hours}h)")
    if size_mb < min_size_mb:
        return Result(WARNING, f"WARNING - newest backup {newest.name} is only {size_mb:.2f} MB "
                               f"(minimum {min_size_mb} MB)")
    return Result(OK, f"OK - {newest.name}, {age_hours:.1f}h old, {size_mb:.2f} MB")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check that the latest backup is fresh and not empty.")
    parser.add_argument("folder", type=Path, help="folder that holds the backup files")
    parser.add_argument("--pattern", default="*", help="glob for backup files (default: *)")
    parser.add_argument("--max-age-hours", type=float, default=26, help="default: 26")
    parser.add_argument("--min-size-mb", type=float, default=0.001, help="default: 0.001")
    args = parser.parse_args(argv)

    result = check_backups(args.folder, args.pattern, args.max_age_hours, args.min_size_mb)
    print(result.message)
    return result.code


if __name__ == "__main__":
    sys.exit(main())
