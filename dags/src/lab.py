import base64
import os
import pickle

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Assignment extension: UCI Wine (via sklearn) + Random Forest classifier
DATA_FILE = "wine.csv"
ARTIFACT_FILENAME = "wine_rf_artifact.pkl"


def load_data():
    """
    Load the wine dataset CSV and return base64-encoded pickled DataFrame (XCom-safe).
    """
    path = os.path.join(os.path.dirname(__file__), "../data", DATA_FILE)
    df = pd.read_csv(path)
    return base64.b64encode(pickle.dumps(df)).decode("ascii")


def data_preprocessing(data_b64: str):
    """
    Train/test split, scale features, return base64-encoded bundle for training.
    """
    df = pickle.loads(base64.b64decode(data_b64))
    df = df.dropna()
    if "target" not in df.columns:
        raise ValueError("Expected a 'target' column for classification")

    y = df["target"].astype(int)
    X = df.drop(columns=["target"])

    X_train, X_test, y_train, y_test = train_test_split(
        X.values,
        y.values,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    bundle = {
        "X_train": X_train_s,
        "X_test": X_test_s,
        "y_train": y_train,
        "y_test": y_test,
    }
    return base64.b64encode(pickle.dumps(bundle)).decode("ascii")


def build_save_model(data_b64: str, filename: str):
    """
    Train RandomForest on scaled training data, persist artifact, return JSON-safe metrics.
    """
    bundle = pickle.loads(base64.b64decode(data_b64))

    clf = RandomForestClassifier(
        n_estimators=120,
        max_depth=8,
        random_state=42,
        n_jobs=-1,
    )
    clf.fit(bundle["X_train"], bundle["y_train"])

    train_acc = float(clf.score(bundle["X_train"], bundle["y_train"]))
    test_acc = float(clf.score(bundle["X_test"], bundle["y_test"]))

    artifact = {
        "model": clf,
        "X_test": bundle["X_test"],
        "y_test": bundle["y_test"],
    }

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "model")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, filename)
    with open(output_path, "wb") as f:
        pickle.dump(artifact, f)

    return {"train_accuracy": train_acc, "test_accuracy": test_acc}


def evaluate_model(filename: str, metrics: dict):
    """
    Load saved artifact, print report, return JSON-safe summary for XCom.
    """
    path = os.path.join(os.path.dirname(__file__), "../model", filename)
    with open(path, "rb") as f:
        artifact = pickle.load(f)

    model = artifact["model"]
    X_test = artifact["X_test"]
    y_test = artifact["y_test"]

    print(f"Train accuracy: {metrics.get('train_accuracy', 0):.4f}")
    print(f"Test accuracy: {metrics.get('test_accuracy', 0):.4f}")

    y_pred = model.predict(X_test)
    print(classification_report(y_test, y_pred, digits=4))

    sample_pred = int(y_pred[0])
    sample_true = int(y_test[0])
    print(f"Holdout row 0 — true class: {sample_true}, predicted: {sample_pred}")

    return {
        "test_accuracy": metrics.get("test_accuracy"),
        "sample_true_class": sample_true,
        "sample_predicted_class": sample_pred,
    }
