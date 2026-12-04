"""A small text model that predicts whether a review recommends the item.

TF-IDF features and logistic regression, trained on 80% of the written reviews
and scored on the other 20% that it never saw.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

from utils.data import load_reviews

_STOPWORDS = set(
    "a an the and or of to in on for with at by from as is are was were be been it its this that these those "
    "i me my we you your he she her they them their so if than then there here have has had do does did will "
    "would can could am im ive".split()
)


@dataclass
class ReviewModel:
    vectoriser: TfidfVectorizer
    classifier: LogisticRegression
    matrix: object
    rows: np.ndarray
    metrics: dict

    def score(self, text: str) -> float:
        """Between 0 and 1; above 0.5 reads like a recommendation."""
        return float(self.classifier.predict_proba(self.vectoriser.transform([text]))[0, 1])

    def known_terms(self, text: str) -> int:
        return int(self.vectoriser.transform([text]).nnz)

    def influences(self, text: str, top: int = 10) -> pd.DataFrame:
        """Phrases in this text that push the score up (positive) or down (negative)."""
        features = self.vectoriser.transform([text]).tocoo()
        names = self.vectoriser.get_feature_names_out()
        weights = self.classifier.coef_[0]
        rows = [(names[j], value * weights[j]) for j, value in zip(features.col, features.data)
                if not all(word in _STOPWORDS for word in names[j].split())]
        table = pd.DataFrame(rows, columns=["phrase", "influence"])
        return table.reindex(table["influence"].abs().sort_values(ascending=False).index).head(top)

    def similar(self, text: str, top: int = 3):
        """Row positions of the most similar real reviews, with cosine similarity."""
        scores = (self.matrix @ self.vectoriser.transform([text]).T).toarray().ravel()
        best = np.argsort(scores)[::-1][:top]
        return [(int(self.rows[i]), float(scores[i])) for i in best if scores[i] > 0.1]


def train(df: pd.DataFrame) -> ReviewModel:
    written = df[df["has_text"]]
    docs = (written["title"] + ". " + written["text"]).to_numpy(dtype=object)
    target = written["recommended"].to_numpy()
    train_docs, test_docs, train_y, test_y = train_test_split(
        docs, target, test_size=0.2, random_state=42, stratify=target)

    vectoriser = TfidfVectorizer(ngram_range=(1, 2), min_df=5, max_features=20000,
                                 sublinear_tf=True, strip_accents="unicode")
    classifier = LogisticRegression(C=2.0, max_iter=2000, class_weight="balanced")
    classifier.fit(vectoriser.fit_transform(train_docs), train_y)

    probability = classifier.predict_proba(vectoriser.transform(test_docs))[:, 1]
    predicted = (probability >= 0.5).astype(int)
    metrics = {
        "test_reviews": len(test_y),
        "auc": roc_auc_score(test_y, probability),
        "accuracy": float((predicted == test_y).mean()),
        "baseline_accuracy": float(max(test_y.mean(), 1 - test_y.mean())),
        # "Not recommended" is the class a product team cares about finding.
        "caught": recall_score(test_y, predicted, pos_label=0),
        "precision": precision_score(test_y, predicted, pos_label=0),
    }
    return ReviewModel(vectoriser, classifier, vectoriser.transform(docs), written.index.to_numpy(), metrics)


@st.cache_resource(show_spinner="Training the review model (a few seconds, first visit only)…")
def load_model() -> ReviewModel:
    return train(load_reviews())
