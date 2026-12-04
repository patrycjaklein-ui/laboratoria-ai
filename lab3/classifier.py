import argparse
import csv
import json
from pathlib import Path

import joblib
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from dataset import DATA, ROOT, read_messages
from modeling import COMPARISON, SCORE_METHODS, TRAIN, dataset_digest, make_model, write_json


MODEL = ROOT / "artifacts" / "spam-classifier.joblib"


def train_model():
    comparison = json.loads(COMPARISON.read_text(encoding="utf-8"))
    if comparison["train_sha256"] != dataset_digest(TRAIN):
        raise ValueError("train.csv does not match the model comparison")
    selected = comparison["selected"]
    rows = read_messages(TRAIN)
    pipeline = make_model(selected["model"])
    pipeline.fit([row["text"] for row in rows], [row["label"] for row in rows])
    return {
        "pipeline": pipeline,
        "model": selected["model"],
        "score_method": SCORE_METHODS[selected["model"]],
        "threshold": selected["threshold"],
        "train_sha256": comparison["train_sha256"],
        "training_messages": len(rows),
    }


def predict(artifact, texts):
    pipeline = artifact["pipeline"]
    method = artifact["score_method"]
    scores = getattr(pipeline, method)(texts)
    if method == "predict_proba":
        spam_column = pipeline.classes_.tolist().index("spam")
        scores = scores[:, spam_column]
    return [
        {"prediction": "spam" if score >= artifact["threshold"] else "ham", "score": float(score)}
        for score in scores
    ]


def save_model(artifact, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, path, compress=3)


def train_command(args):
    artifact = train_model()
    save_model(artifact, args.model)
    print(f"Saved {artifact['model']} trained on {artifact['training_messages']} messages to {args.model}")


def predict_command(args):
    artifact = joblib.load(args.model)
    print(json.dumps(predict(artifact, [args.text])[0]))


def evaluate_command(args):
    artifact = joblib.load(args.model)
    rows = read_messages(args.validation)
    outcomes = predict(artifact, [row["text"] for row in rows])
    truth = [row["label"] for row in rows]
    predictions = [outcome["prediction"] for outcome in outcomes]
    matrix = confusion_matrix(truth, predictions, labels=["ham", "spam"])
    tn, fp, fn, tp = (int(value) for value in matrix.ravel())
    precision, recall, f1, _ = precision_recall_fscore_support(
        truth, predictions, average="binary", pos_label="spam", zero_division=0
    )
    report = {
        "model": artifact["model"],
        "threshold": artifact["threshold"],
        "score_method": artifact["score_method"],
        "validation_sha256": dataset_digest(args.validation),
        "messages": len(rows),
        "spam_precision": float(precision),
        "spam_recall": float(recall),
        "spam_f1": float(f1),
        "confusion_matrix": {
            "label_order": ["ham", "spam"],
            "rows_actual_columns_predicted": [[tn, fp], [fn, tp]],
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "true_positives": tp,
        },
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "predictions.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["message_id", "label", "prediction", "score"])
        writer.writeheader()
        for row, outcome in zip(rows, outcomes, strict=True):
            writer.writerow({"message_id": row["message_id"], "label": row["label"], **outcome})
    write_json(args.output_dir / "evaluation.json", report)
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Local spam classifier.")
    commands = parser.add_subparsers(dest="command", required=True)

    train = commands.add_parser("train", help="Train the selected model and save it.")
    train.add_argument("--model", type=Path, default=MODEL)
    train.set_defaults(handler=train_command)

    prediction = commands.add_parser("predict", help="Classify one message with a saved model.")
    prediction.add_argument("--model", type=Path, default=MODEL)
    prediction.add_argument("--text", required=True)
    prediction.set_defaults(handler=predict_command)

    evaluation = commands.add_parser("evaluate", help="Evaluate a saved model on labeled CSV data.")
    evaluation.add_argument("--model", type=Path, default=MODEL)
    evaluation.add_argument("--validation", type=Path, default=DATA / "validation.csv")
    evaluation.add_argument("--output-dir", type=Path, default=ROOT / "results")
    evaluation.set_defaults(handler=evaluate_command)

    args = parser.parse_args()
    args.handler(args)


if __name__ == "__main__":
    main()
