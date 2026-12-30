"""Build a clean, shareable source archive without local/ignored files."""
from __future__ import annotations

import argparse
from pathlib import Path
import zipfile

EXCLUDE_DIRS = {
    ".git",
    ".github",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    "dist",
}

EXCLUDE_FILES = {
    ".DS_Store",
}

EXCLUDE_SUFFIXES = (
    ".pyc",
    ".pyo",
    ".tmp",
    ".corrupt.bak",
    ".zip",
)

EXCLUDE_REL_PATHS = {
    Path("data/save.json"),
    Path("data/settings.json"),
}


def should_include(rel_path: Path) -> bool:
    if any(part in EXCLUDE_DIRS for part in rel_path.parts):
        return False
    if rel_path.name in EXCLUDE_FILES:
        return False
    if rel_path.name.endswith(EXCLUDE_SUFFIXES):
        return False
    if rel_path in EXCLUDE_REL_PATHS:
        return False
    return True


def build_zip(root: Path, output_path: Path) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    archive_root = root.name
    count = 0
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if not should_include(rel):
                continue
            zf.write(path, arcname=str(Path(archive_root) / rel))
            count += 1
    return count


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Create a clean shareable zip of Dora's Adventure.")
    parser.add_argument(
        "--output",
        type=Path,
        default=root / "dist" / "DorasAdventure-clean.zip",
        help="Output zip file path (default: dist/DorasAdventure-clean.zip).",
    )
    args = parser.parse_args()
    out = args.output if args.output.is_absolute() else (Path.cwd() / args.output)
    count = build_zip(root, out)
    size_kb = out.stat().st_size / 1024.0
    print(f"Created {out} ({count} files, {size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
