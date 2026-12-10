import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET = BASE_DIR / "news_dataset.csv"
MODEL_DIR = BASE_DIR / "classifier" / "models"
MODEL_PATH = MODEL_DIR / "news_classifier.joblib"

CATEGORIES = [
    "politics",
    "economy",
    "society",
    "technology",
    "world",
    "other",
]


def main():
    df = pd.read_csv(DATASET).fillna("")

    df = df[df["category"].isin(CATEGORIES)].copy()

    df["text"] = (
        df["title"]
        + " "
        + df["title"]
        + " "
        + df["summary"]
        + " "
        + df["content"].str[:2000]
    )

    print("Количество новостей:", len(df))
    print("\nРаспределение категорий:")
    print(df["category"].value_counts())

    counts = df["category"].value_counts()

    missing = [category for category in CATEGORIES if counts.get(category, 0) < 2]

    if missing:
        raise ValueError(f"Недостаточно примеров категорий: {missing}")

    X = df["text"]
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    features = FeatureUnion(
        [
            (
                "word",
                TfidfVectorizer(
                    analyzer="word",
                    ngram_range=(1, 2),
                    min_df=2,
                    max_features=50000,
                    sublinear_tf=True,
                ),
            ),
            (
                "char",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=2,
                    max_features=50000,
                    sublinear_tf=True,
                ),
            ),
        ]
    )

    model = Pipeline(
        [
            ("features", features),
            (
                "classifier",
                LogisticRegression(
                    max_iter=2000,
                    class_weight="balanced",
                    C=2.0,
                ),
            ),
        ]
    )

    print("\nНачинаем обучение...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\nAccuracy:", accuracy_score(y_test, predictions))

    print("\nОтчёт:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0,
        )
    )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("\nМодель сохранена:", MODEL_PATH)


if __name__ == "__main__":
    main()
