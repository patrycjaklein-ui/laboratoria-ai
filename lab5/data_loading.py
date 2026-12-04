import csv
from dataclasses import dataclass
from pathlib import Path

from PIL import Image


DATA_DIR = Path(__file__).resolve().parent / "dataset" / "data"
IMAGE_SIZE = (8, 8)


@dataclass(frozen=True)
class DigitExample:
    image_id: str
    image_path: Path
    label: int


def read_split(data_dir: Path, split: str) -> list[DigitExample]:
    csv_path = data_dir / f"{split}.csv"
    with csv_path.open(encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file)
        if rows.fieldnames != ["image_id", "image_path", "label"]:
            raise ValueError(f"{csv_path}: oczekiwane kolumny image_id, image_path, label.")
        return [
            DigitExample(row["image_id"], data_dir / row["image_path"], int(row["label"]))
            for row in rows
        ]


def read_pixels(image_path: Path) -> list[float]:
    """Odczytuje jasności PNG wierszami i skaluje je do zakresu 0–1."""
    try:
        with Image.open(image_path) as image:
            if image.format != "PNG" or image.mode != "L" or image.size != IMAGE_SIZE:
                raise ValueError(f"{image_path}: oczekiwano PNG 8 × 8 w 8-bitowej skali szarości.")
            return [value / 255 for value in image.tobytes()]
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Brak pliku obrazu: {image_path}") from error
    except OSError as error:
        raise ValueError(f"{image_path}: nie można odczytać obrazu.") from error
