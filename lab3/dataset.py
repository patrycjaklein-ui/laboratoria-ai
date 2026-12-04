import argparse
import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
COLUMNS = ["message_id", "text", "label"]
LABELS = {"ham", "spam"}


def read_messages(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{path}: expected columns {COLUMNS}")
        rows = list(reader)
    if not rows:
        raise ValueError(f"{path}: no messages")

    seen_ids = set()
    for row_number, row in enumerate(rows, start=1):
        message_id, text, label = (row[column] for column in COLUMNS)
        if None in row or not message_id or not text or label not in LABELS:
            raise ValueError(f"{path}: invalid message record {row_number}")
        if message_id in seen_ids:
            raise ValueError(f"{path}: duplicate message_id {message_id}")
        seen_ids.add(message_id)
    return rows


def verify_split(path, expected):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected["sha256"]:
        raise ValueError(f"{path}: SHA-256 mismatch")

    rows = read_messages(path)
    counts = {
        "rows": len(rows),
        "ham": sum(row["label"] == "ham" for row in rows),
        "spam": sum(row["label"] == "spam" for row in rows),
    }
    if counts != {key: expected[key] for key in counts}:
        raise ValueError(f"{path}: counts do not match the manifest")
    multiline = sum("\n" in row["text"] for row in rows)
    print(f"{path.name}: {counts}; multiline={multiline}; SHA-256 OK")
    return {row["message_id"] for row in rows}


def main():
    parser = argparse.ArgumentParser(description="Verify the original lab datasets.")
    parser.parse_args()
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    train_ids = verify_split(DATA / "train.csv", manifest["files"]["train.csv"])
    validation_ids = verify_split(
        DATA / "validation.csv", manifest["files"]["validation.csv"]
    )
    if train_ids & validation_ids:
        raise ValueError("Train and validation share message IDs")
    print("Train/validation message ID overlap: 0")


if __name__ == "__main__":
    main()
