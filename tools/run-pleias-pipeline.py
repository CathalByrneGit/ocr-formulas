"""Run a verified Pleias snapshot through its upstream document adapter."""

import argparse
import hashlib
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("formula", type=Path)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    formula = json.loads(args.formula.read_text())
    if formula["schema"] != 1 or formula["id"] not in (
        "pleias-document", "pleias-extended-document"
    ):
        raise ValueError("Unsupported Pleias document contract")
    lock_path = args.formula.resolve().parents[1] / formula["artifact_lock"]
    lock = json.loads(lock_path.read_text())
    runtime = {key: value for key, value in formula["implementations"]["upstream-python"].items()
               if key != "verification"}
    if runtime != dict(source_revision=lock["revision"],
                       entrypoint="pleias_ocr.PleiasOCR.predict_file"):
        raise ValueError("Formula runtime and snapshot lock differ")
    snapshot = args.snapshot.resolve()
    files = lock["files"]
    actual = {p.relative_to(snapshot).as_posix()
              for folder in ("pleias_ocr", "onnx")
              for p in (snapshot / folder).rglob("*") if p.is_file()}
    if actual != set(files):
        raise ValueError("Expected exactly the locked source and ONNX files")
    for name, meta in files.items():
        p = snapshot / name
        with p.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if p.stat().st_size != meta["size"] or digest != meta["sha256"]:
            raise ValueError(f"Snapshot artifact mismatch: {name}")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(snapshot))
    from pleias_ocr import PleiasOCR

    defaults = formula["defaults"].copy()
    engine = PleiasOCR(snapshot / "onnx", threads=defaults.pop("threads"),
                       device=defaults.pop("device"))
    result = engine.predict_file(args.image, **defaults)
    print(json.dumps({key: result[key] for key in formula["output"]["formats"]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
