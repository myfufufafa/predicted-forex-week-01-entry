"""Sandbox entrypoint: copy the bind receipt to /output, byte-identical."""

from __future__ import annotations

import shutil
from pathlib import Path


def main() -> int:
    source = Path("/bot/PREDICTED.json")
    if not source.exists():
        source = Path(__file__).with_name("PREDICTED.json")
    target = Path("/output/PREDICTED.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
