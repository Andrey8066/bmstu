import joblib

from functools import lru_cache
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parent / "models" / "news_classifier.joblib"


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        return None

    return joblib.load(MODEL_PATH)


def predict_category(title, summary="", content=""):
    model = load_model()

    if model is None:
        return None

    text = f"{title} {title} " f"{summary} " f"{content[:2000]}"

    return model.predict([text])[0]
