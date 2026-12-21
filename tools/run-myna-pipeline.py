"""Execute the catalogue's Myna document contract with its upstream adapter."""

import argparse
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("formula", type=Path)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("document", type=Path)
    args = parser.parse_args()
    formula_path = args.formula.resolve()
    formula = json.loads(formula_path.read_text())
    if formula["schema"] != 1 or formula["id"] != "myna-document":
        raise ValueError("Unsupported pipeline contract")
    runtime = {key: value for key, value in formula["implementations"]["upstream-python"].items()
               if key != "verification"}
    if runtime != dict(package="myna-ocr", version="1.0.0",
                       entrypoint="myna_ocr.Converter.convert"):
        raise ValueError("Unsupported runtime binding")
    if version("myna-ocr") != runtime["version"]:
        raise ValueError("Install the pinned myna-ocr runtime")
    lock_path = formula_path.parents[1] / formula["artifact_lock"]
    lock = json.loads(lock_path.read_text())
    files = lock["files"]
    if any(Path(name).name != name or name in (".", "..") for name in files):
        raise ValueError("Expected flat model filenames")
    missing = {name for stage in formula["stages"] for name in stage.get("artifacts", [])
               if name not in files}
    if missing:
        raise ValueError(f"Unknown stage artifacts: {sorted(missing)}")
    if {p.name for p in args.model_dir.iterdir()} != set(files):
        raise ValueError("Model directory must contain exactly the locked artifacts")
    for name, metadata in files.items():
        p = args.model_dir / name
        with p.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if p.stat().st_size != metadata["size"] or digest != metadata["sha256"]:
            raise ValueError(f"Artifact checksum or size mismatch: {name}")
    # Myna reads these settings during import. Use package defaults.
    for key in list(os.environ):
        if key.startswith("MYNA_"):
            del os.environ[key]
    from myna_ocr import Converter

    engine = Converter(str(args.model_dir), threads=formula["defaults"]["threads"])
    pages = engine.convert(str(args.document), max_pages=formula["defaults"]["max_pages"])
    print(json.dumps({"pages": [{"index": index, "html": page.html}
                                for index, page in pages]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
