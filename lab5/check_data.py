import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image

from data_loading import DATA_DIR, read_pixels, read_split


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check_splits() -> None:
    all_examples = []
    for split, expected_per_digit in (("train", 60), ("validation", 20), ("test", 20)):
        examples = read_split(DATA_DIR, split)
        expected_counts = dict.fromkeys(range(10), expected_per_digit)
        require(Counter(example.label for example in examples) == expected_counts,
                f"{split}: nieprawidłowa liczebność klas.")
        all_examples.extend(examples)
        print(f"{split}: {len(examples)} rekordów, po {expected_per_digit} dla każdej cyfry.")

    ids = {example.image_id for example in all_examples}
    paths = {example.image_path for example in all_examples}
    require(len(ids) == len(all_examples), "Powtórzone identyfikatory obrazów.")
    require(len(paths) == len(all_examples), "Powtórzone ścieżki obrazów.")
    require(paths == set((DATA_DIR / "images").glob("*.png")),
            "Ścieżki w CSV nie odpowiadają dokładnie plikom PNG na dysku.")
    for path in sorted(paths):
        pixels = read_pixels(path)
        require(len(pixels) == 64 and all(0 <= value <= 1 for value in pixels),
                f"{path}: nieprawidłowe wartości pikseli.")
    print(f"{len(paths)} obrazów odczytano jako 64 jasności z zakresu 0–1.")
    print("Identyfikatory i ścieżki są unikalne we wszystkich trzech zbiorach.")


def check_image_reader() -> None:
    with TemporaryDirectory() as folder:
        root = Path(folder)
        known_image = root / "known.png"
        # Kolejne wiersze mają kolejno wartości 0–62, a ostatni piksel ma jasność 255.
        original_pixels = bytes([*range(63), 255])
        Image.frombytes("L", (8, 8), original_pixels).save(known_image)
        require(read_pixels(known_image) == [value / 255 for value in original_pixels],
                "Nieprawidłowa kolejność pikseli lub skala jasności.")
        print("Sprawdzono kolejność wszystkich 64 pikseli oraz skalowanie 0 → 0 i 255 → 1.")

        wrong_size = root / "wrong_size.png"
        Image.new("L", (9, 8)).save(wrong_size)
        try:
            read_pixels(wrong_size)
        except ValueError as error:
            require("8 × 8" in str(error), f"Niejednoznaczny komunikat: {error}")
            print(f"Złe wymiary: {error}")
        else:
            raise ValueError("Zaakceptowano PNG o złych wymiarach.")

        missing_path = root / "missing.png"
        try:
            read_pixels(missing_path)
        except FileNotFoundError as error:
            require("Brak pliku obrazu" in str(error), f"Niejednoznaczny komunikat: {error}")
            print(f"Brak pliku: {error}")
        else:
            raise ValueError("Zaakceptowano nieistniejącą ścieżkę.")


def check_archive_copy(archive_path: Path) -> None:
    dataset_root = DATA_DIR.parent
    with ZipFile(archive_path) as archive:
        file_entries = [entry for entry in archive.infolist() if not entry.is_dir()]
        expected_paths = {dataset_root / entry.filename for entry in file_entries}
        actual_paths = {path for path in dataset_root.rglob("*") if path.is_file()}
        require(actual_paths == expected_paths, "Lista plików kopii różni się od archiwum.")
        for entry in file_entries:
            path = dataset_root / entry.filename
            require(path.read_bytes() == archive.read(entry), f"Zmieniona zawartość: {path}")
    print(f"Kopia danych: wszystkie {len(file_entries)} pliki są identyczne bajtowo z ZIP.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sprawdź dane i odczyt obrazów do Labu 5.")
    parser.add_argument("archive", type=Path, help="Ścieżka do oryginalnego lab-5-data.zip.")
    args = parser.parse_args()
    check_archive_copy(args.archive)
    check_splits()
    check_image_reader()


if __name__ == "__main__":
    main()
