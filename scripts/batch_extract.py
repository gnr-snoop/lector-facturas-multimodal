from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


SUPPORTED_SUFFIXES = {".pdf", ".jpg", ".jpeg"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the invoice CLI for every supported file in the input folder and write one JSON file per extraction."
    )
    parser.add_argument(
        "--input-dir",
        default=str(project_root() / "input"),
        help="Folder containing invoice files. Defaults to the project's input folder.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(project_root() / "output"),
        help="Folder where JSON outputs will be written. Defaults to the project's output folder.",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Recursively scan the input directory.",
    )
    return parser


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def find_input_files(input_dir: Path, recursive: bool) -> list[Path]:
    iterator = input_dir.rglob("*") if recursive else input_dir.iterdir()
    return sorted(path for path in iterator if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES)


def build_output_path(input_dir: Path, output_dir: Path, source_file: Path) -> Path:
    relative_path = source_file.relative_to(input_dir)
    return output_dir / relative_path.with_suffix(".json")


def run_cli(source_file: Path, output_file: Path) -> subprocess.CompletedProcess[str]:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable,
        "-m",
        "invoice_extractor.cli",
        str(source_file),
        "--output",
        str(output_file),
    ]
    return subprocess.run(command, capture_output=True, text=True, check=False)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    input_dir = Path(args.input_dir).resolve()
    output_dir = Path(args.output_dir).resolve()

    if not input_dir.is_dir():
        parser.error(f"Input directory does not exist: {input_dir}")

    files = find_input_files(input_dir, recursive=args.recursive)
    if not files:
        print(f"No supported files found in {input_dir}")
        return 0

    failures: list[tuple[Path, str]] = []

    for source_file in files:
        output_file = build_output_path(input_dir, output_dir, source_file)
        result = run_cli(source_file, output_file)

        if result.returncode == 0:
            print(f"OK  {source_file.name} -> {output_file}")
            continue

        message = result.stderr.strip() or result.stdout.strip() or f"CLI exited with code {result.returncode}"
        failures.append((source_file, message))
        print(f"FAIL {source_file.name}: {message}")

    print(f"Processed {len(files)} file(s). Success: {len(files) - len(failures)}. Failed: {len(failures)}.")

    if failures:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())