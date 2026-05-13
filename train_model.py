"""
train_model.py - Train and save the stress prediction model.
dataset.csv and model.pkl are in the same folder as this script.
"""

import os
import pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "dataset.csv")
MODEL_PATH   = os.path.join(BASE_DIR, "model.pkl")


def train_and_save():
    print("[ML] Loading dataset from:", DATASET_PATH)
    df = pd.read_csv(DATASET_PATH)

    X = df[["sleep", "study", "exercise", "social_media"]]
    y = df["stress_level"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    acc = accuracy_score(y_test, model.predict(X_test))
    print(f"[ML] Model trained. Test accuracy: {acc:.2%}")

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    print("[ML] model.pkl saved to:", MODEL_PATH)
    return model


def load_model():
    if not os.path.exists(MODEL_PATH):
        print("[ML] model.pkl not found — training now...")
        return train_and_save()
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    print("[ML] model.pkl loaded from:", MODEL_PATH)
    return model


if __name__ == "__main__":
    train_and_save()