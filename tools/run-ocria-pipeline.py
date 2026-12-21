"""Run OCRia using an existing LiteParse binary and licensed local bundle."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("formula", type=Path)
    parser.add_argument("models_root", type=Path)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--lit", default="lit")
    args = parser.parse_args()
    formula = json.loads(args.formula.read_text())
    if formula["schema"] != 1 or formula["id"] != "ocria-nano-document":
        raise ValueError("Unsupported OCRia document contract")
    runtime = formula["implementations"]["upstream-liteparse"]
    if runtime["entrypoint"] != "lit parse":
        raise ValueError("Unsupported LiteParse entry point")
    lock_path = args.formula.resolve().parents[1] / formula["artifact_lock"]
    files = json.loads(lock_path.read_text())["files"]
    directory = args.models_root.resolve() / "ocria-nano"
    for name, metadata in files.items():
        if Path(name).name != name or name in (".", ".."):
            raise ValueError("Expected flat model paths")
        p = directory / name
        with p.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if p.stat().st_size != metadata["size"] or digest != metadata["sha256"]:
            raise ValueError(f"OCRia artifact mismatch: {name}")
    reported = subprocess.check_output([args.lit, "--version"], text=True).strip()
    if not re.fullmatch(r"(?:lit|liteparse) " + re.escape(runtime["version"]), reported):
        raise ValueError(f"Unexpected LiteParse version: {reported}")
    opts = formula["defaults"]
    if opts["ocr_backend"] != "ocria-nano" or formula["output"]["format"] != "markdown":
        raise ValueError("Unsupported OCRia backend or output format")
    env = dict(os.environ, LITEPARSE_MODEL_DIR=str(directory.parent))
    subprocess.run([args.lit, "parse", str(args.pdf.resolve()),
                    "--ocr-backend", "ocria-nano", "--format", "markdown",
                    "--dpi", str(opts["dpi"]), "--max-pages", str(opts["max_pages"]),
                    "--ocr-language", opts["ocr_language"]], env=env, check=True)


if __name__ == "__main__":
    main()
