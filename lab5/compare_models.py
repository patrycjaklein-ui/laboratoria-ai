import argparse
import json
from itertools import product
from pathlib import Path

from sklearn.metrics import confusion_matrix
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

from data_loading import DATA_DIR, read_pixels, read_split


DIGITS = range(10)
SVM_ADVANTAGE = 5
RESULT_PATH = Path(__file__).resolve().with_name("wyniki_walidacji.json")


def knn_configurations():
    # Kolejność rozstrzyga remis: równe wagi, następnie mniejsze k.
    for weights in ("uniform", "distance"):
        for k in (1, 3, 5, 9, 15):
            if k == 1 and weights == "distance":
                continue
            yield {"k": k, "weights": weights}


def svm_configurations():
    # Kolejność rozstrzyga remis: mniejsze C, następnie mniejsze gamma.
    for c, gamma in product((0.1, 1, 10, 100), (0.01, 0.03, 0.1, 0.3, 1)):
        yield {"C": c, "gamma": gamma}


def make_knn(k, weights):
    return KNeighborsClassifier(n_neighbors=k, weights=weights, metric="euclidean",
                                algorithm="brute")


def make_svm(C, gamma):
    return SVC(kernel="rbf", C=C, gamma=gamma)


def evaluate(configurations, estimator, train, validation):
    x_train, y_train = train
    x_validation, y_validation = validation
    scores = []
    predictions = []
    for parameters in configurations:
        model = estimator(**parameters)
        model.fit(x_train, y_train)
        predicted = model.predict(x_validation).tolist()
        correct = sum(actual == guess for actual, guess in zip(y_validation, predicted, strict=True))
        scores.append({
            "parameters": parameters,
            "correct": correct,
            "errors": len(y_validation) - correct,
            "accuracy": correct / len(y_validation),
        })
        predictions.append(predicted)

    best_index = max(range(len(scores)), key=lambda index: scores[index]["correct"])
    return scores, scores[best_index], predictions[best_index]


def load(split):
    examples = read_split(DATA_DIR, split)
    features = [read_pixels(example.image_path) for example in examples]
    labels = [example.label for example in examples]
    return examples, (features, labels)


def main():
    parser = argparse.ArgumentParser(description="Porównaj k-NN i SVM na walidacji.")
    parser.add_argument("--output", type=Path, default=RESULT_PATH,
                        help="Ścieżka do zapisu wyników w formacie JSON.")
    args = parser.parse_args()
    _, train = load("train")
    examples, validation = load("validation")

    knn_scores, best_knn, knn_predictions = evaluate(
        knn_configurations(), make_knn, train, validation,
    )
    svm_scores, best_svm, svm_predictions = evaluate(
        svm_configurations(), make_svm, train, validation,
    )
    margin = best_svm["correct"] - best_knn["correct"]
    chosen = "svm" if margin >= SVM_ADVANTAGE else "knn"
    labels = validation[1]

    report = {
        "train_count": len(train[1]),
        "validation_count": len(labels),
        "configurations": {"knn": knn_scores, "svm": svm_scores},
        "best_configurations": {"knn": best_knn, "svm": best_svm},
        "selection": {
            "svm_required_correct_advantage": SVM_ADVANTAGE,
            "svm_correct_advantage": margin,
            "chosen_model": chosen,
        },
        "confusion_matrices": {
            "labels": list(DIGITS),
            "rows": "actual",
            "columns": "predicted",
            "knn": confusion_matrix(labels, knn_predictions, labels=list(DIGITS)).tolist(),
            "svm": confusion_matrix(labels, svm_predictions, labels=list(DIGITS)).tolist(),
        },
        "predictions": [
            {
                "image_id": example.image_id,
                "image_path": example.image_path.relative_to(DATA_DIR).as_posix(),
                "actual": example.label,
                "knn": knn,
                "svm": svm,
            }
            for example, knn, svm in zip(examples, knn_predictions, svm_predictions, strict=True)
        ],
    }
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    print(f"k-NN: {best_knn['correct']}/{len(labels)}, {best_knn['parameters']}")
    print(f"SVM: {best_svm['correct']}/{len(labels)}, {best_svm['parameters']}")
    print(f"Wybrany model: {chosen}. Wyniki: {args.output}")


if __name__ == "__main__":
    main()
