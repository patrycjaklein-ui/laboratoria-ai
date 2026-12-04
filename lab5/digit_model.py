import argparse
from collections import Counter
from pathlib import Path
from pickle import UnpicklingError
from tempfile import TemporaryDirectory
from zlib import error as ZlibError

from joblib import dump, load as load_joblib
from sklearn.neighbors import KNeighborsClassifier

from data_loading import IMAGE_SIZE, read_pixels


MODEL_PATH = Path(__file__).resolve().with_name("model.joblib")
INPUT_FORMAT = {
    "format": "PNG",
    "mode": "L",
    "size": IMAGE_SIZE,
    "pixel_order": "row-major",
    "scale_divisor": 255,
}
FORMAT_VERSION = 1
FIT_SPLITS = ("train", "validation")


def load_model(path: Path) -> KNeighborsClassifier:
    try:
        bundle = load_joblib(path)
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Brak pliku modelu: {path}") from error
    except (AttributeError, EOFError, ImportError, IndexError, KeyError, OSError,
            TypeError, UnpicklingError, ValueError, ZlibError) as error:
        raise ValueError(f"{path}: nie można odczytać pliku jako zapisanego modelu Labu 5.") from error

    required_keys = {"format_version", "input_format", "estimator"}
    if not isinstance(bundle, dict) or not required_keys.issubset(bundle):
        raise ValueError(f"{path}: plik nie zawiera kompletnego zapisu modelu Labu 5.")
    if bundle["format_version"] != FORMAT_VERSION or bundle["input_format"] != INPUT_FORMAT:
        raise ValueError(f"{path}: niezgodny format modelu lub obrazu wejściowego.")

    model = bundle["estimator"]
    width, height = IMAGE_SIZE
    if not isinstance(model, KNeighborsClassifier) or getattr(model, "n_features_in_", None) != width * height:
        raise ValueError(f"{path}: plik nie zawiera dopasowanego klasyfikatora k-NN dla obrazu 8 × 8.")
    return model


def predict_digit(model, image_path: Path) -> int:
    return int(model.predict([read_pixels(image_path)])[0])


def fit_model(model_path: Path) -> None:
    from compare_models import load, make_knn

    train_examples, (train_features, train_labels) = load(FIT_SPLITS[0])
    validation_examples, (validation_features, validation_labels) = load(FIT_SPLITS[1])
    examples = train_examples + validation_examples
    ids = {example.image_id for example in examples}
    image_paths = {example.image_path for example in examples}
    labels = train_labels + validation_labels
    if len(train_examples) != 600 or len(validation_examples) != 200:
        raise ValueError("Oczekiwano 600 przykładów treningowych i 200 walidacyjnych.")
    if len(ids) != 800 or len(image_paths) != 800 or Counter(labels) != dict.fromkeys(range(10), 80):
        raise ValueError("Oczekiwano 800 odrębnych przykładów, po 80 na cyfrę.")

    model = make_knn(k=1, weights="uniform").fit(train_features + validation_features, labels)
    bundle = {
        "format_version": FORMAT_VERSION,
        "input_format": INPUT_FORMAT,
        "fit_splits": FIT_SPLITS,
        "estimator": model,
    }
    probe_features = train_features[:3] + validation_features[:3]
    before_save = model.predict(probe_features).tolist()
    with TemporaryDirectory(dir=model_path.parent) as directory:
        temporary_model = Path(directory) / model_path.name
        dump(bundle, temporary_model, compress=3)
        after_load = load_model(temporary_model).predict(probe_features).tolist()
        if after_load != before_save:
            raise ValueError("Przewidywania zmieniły się po wczytaniu modelu.")
        temporary_model.replace(model_path)

    print(f"Zapisano model dopasowany na {model.n_samples_fit_} obrazach: {model_path}")
    print(f"Przewidywania zgodne przed zapisem i po wczytaniu: {len(probe_features)} obrazów.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Dopasuj k-NN lub rozpoznaj pojedynczą cyfrę.")
    commands = parser.add_subparsers(dest="command", required=True)
    fit = commands.add_parser("fit", help="Dopasuj model na train i validation.")
    fit.add_argument("--model", type=Path, default=MODEL_PATH)
    predict = commands.add_parser("predict", help="Wczytaj model i zwróć cyfrę z obrazu.")
    predict.add_argument("image", type=Path, help="PNG 8 × 8 w skali szarości.")
    predict.add_argument("--model", type=Path, default=MODEL_PATH)
    args = parser.parse_args()
    try:
        if args.command == "fit":
            fit_model(args.model)
        else:
            print(predict_digit(load_model(args.model), args.image))
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
