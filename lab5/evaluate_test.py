import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from sklearn.metrics import confusion_matrix

from data_loading import DATA_DIR, read_pixels, read_split
from digit_model import MODEL_PATH, load_model


DIGITS = list(range(10))
OUTPUT_DIR = Path(__file__).resolve().parent


def render_errors(examples: list[dict], output_path: Path) -> None:
    card_width = 212
    width = max(440, 24 + card_width * len(examples))
    canvas = Image.new("RGB", (width, 312), "#f2f4f7")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.load_default(size=22)
    label = ImageFont.load_default(size=17)
    small = ImageFont.load_default(size=13)
    draw.text((16, 14), "Wybrane obrazy z testu", font=title, fill="#192842")

    if not examples:
        draw.text((16, 55), "Wszystkie obrazy rozpoznane poprawnie.",
                  font=label, fill="#192842")

    for index, example in enumerate(examples):
        left = 16 + index * card_width
        draw.rounded_rectangle((left, 53, left + 204, 295), radius=8, fill="white",
                               outline="#c1ccda")
        draw.text((left + 12, 65), f"Cyfra na obrazie: {example['actual']}",
                  font=label, fill="#192842")
        draw.text((left + 12, 87), f"Model: {example['predicted']}",
                  font=label, fill="#a24420")
        with Image.open(DATA_DIR / example["image_path"]) as image:
            preview = image.resize((160, 160), Image.Resampling.NEAREST)
            canvas.paste(preview, (left + 22, 111))
        draw.text((left + 12, 276), example["image_id"], font=small, fill="#41536c")
    canvas.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Oceń zapisany model na zbiorze testowym.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    output_dir = args.output_dir

    examples = read_split(DATA_DIR, "test")
    ids = {example.image_id for example in examples}
    paths = {example.image_path for example in examples}
    actual = [example.label for example in examples]
    if len(ids) != 200 or len(paths) != 200 or Counter(actual) != dict.fromkeys(DIGITS, 20):
        raise ValueError("Oczekiwano 200 odrębnych obrazów testowych, po 20 na cyfrę.")

    model_hash = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    model = load_model(MODEL_PATH)
    predicted = model.predict([read_pixels(example.image_path) for example in examples]).tolist()
    rows = [
        {"image_id": example.image_id,
         "image_path": example.image_path.relative_to(DATA_DIR).as_posix(),
         "actual": example.label,
         "predicted": guess}
        for example, guess in zip(examples, predicted, strict=True)
    ]
    errors = [row for row in rows if row["actual"] != row["predicted"]]
    groups = Counter((row["actual"], row["predicted"]) for row in errors)
    ordered_groups = sorted(groups, key=lambda pair: (-groups[pair], pair))
    shown = [
        next(row for row in errors if (row["actual"], row["predicted"]) == pair)
        for pair in ordered_groups[:4]
    ]
    correct = len(rows) - len(errors)
    report = {
        "model_sha256": model_hash,
        "test_count": len(rows),
        "correct": correct,
        "errors": len(errors),
        "accuracy": correct / len(rows),
        "confusion_matrix": {
            "labels": DIGITS,
            "rows": "actual",
            "columns": "predicted",
            "values": confusion_matrix(actual, predicted, labels=DIGITS).tolist(),
        },
        "confusions": [
            {"actual": true, "predicted": guess, "count": groups[true, guess]}
            for true, guess in ordered_groups
        ],
        "illustrated_errors": shown,
        "predictions": rows,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    render_errors(shown, output_dir / "bledy_testowe.png")
    (output_dir / "wyniki_testu.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    print(f"Test: {correct}/{len(rows)} poprawnych ({report['accuracy']:.1%}), pomyłki: {len(errors)}.")
    print("Zapisano wyniki_testu.json i bledy_testowe.png.")


if __name__ == "__main__":
    main()
