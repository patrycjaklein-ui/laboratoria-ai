import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

from dataset import DATA, ROOT, read_messages


TRAIN = DATA / "train.csv"
COMPARISON = ROOT / "results" / "comparison.json"
SEED = 2026
FOLDS = 5
BUDGETS = (0, 1, 3)
LOGISTIC = "logistic_regression"
SVM = "linear_svm"
SCORE_METHODS = {LOGISTIC: "predict_proba", SVM: "decision_function"}


def make_model(name):
    classifier = {
        LOGISTIC: LogisticRegression(max_iter=1000, random_state=SEED),
        SVM: LinearSVC(dual=True, random_state=SEED),
    }[name]
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), classifier)


def dataset_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evaluate_thresholds(labels, scores):
    is_spam = labels == "spam"
    thresholds = np.append(np.unique(scores), np.nextafter(scores.max(), np.inf))
    options = []
    for threshold in thresholds:
        predicted_spam = scores >= threshold
        options.append({
            "threshold": float(threshold),
            "true_positives": int(np.count_nonzero(predicted_spam & is_spam)),
            "false_positives": int(np.count_nonzero(predicted_spam & ~is_spam)),
        })
    return {
        str(budget): max(
            (point for point in options if point["false_positives"] <= budget),
            key=lambda point: (
                point["true_positives"], -point["false_positives"], point["threshold"]
            ),
        )
        for budget in BUDGETS
    }


def best_model_for_budget(models, budget):
    logistic = models[LOGISTIC][str(budget)]
    svm = models[SVM][str(budget)]
    more_spam = svm["true_positives"] - logistic["true_positives"]
    fewer_alarms = logistic["false_positives"] - svm["false_positives"]
    if (more_spam >= 5 and fewer_alarms >= 0) or (more_spam >= 0 and fewer_alarms >= 2):
        return {"model": SVM, "budget": budget, **svm}
    return {"model": LOGISTIC, "budget": budget, **logistic}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def compare_models():
    rows = read_messages(TRAIN)
    texts = [row["text"] for row in rows]
    labels = np.array([row["label"] for row in rows])
    cv = StratifiedKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    splits = list(cv.split(texts, labels))
    models = {}
    for model_name, method in SCORE_METHODS.items():
        scores = cross_val_predict(
            make_model(model_name), texts, labels, cv=splits, method=method
        )
        # With the fixed ham/spam labels, the second probability column is spam.
        if method == "predict_proba":
            scores = scores[:, 1]
        models[model_name] = evaluate_thresholds(labels, scores)

    standard = best_model_for_budget(models, 1)
    relaxed = best_model_for_budget(models, 3)
    selected = relaxed if relaxed["true_positives"] >= standard["true_positives"] + 5 else standard
    return {
        "train_sha256": dataset_digest(TRAIN),
        "folds": FOLDS,
        "seed": SEED,
        "ham": int(np.count_nonzero(labels == "ham")),
        "spam": int(np.count_nonzero(labels == "spam")),
        "models": models,
        "selected": selected,
    }


def main():
    parser = argparse.ArgumentParser(description="Compare both models on train.csv.")
    parser.parse_args()
    report = compare_models()
    write_json(COMPARISON, report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
