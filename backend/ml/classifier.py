import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os


class CropClassifier:
    def __init__(self, model_path: Optional[str] = None):
        self.model: Optional[RandomForestClassifier] = None
        self.label_encoder = LabelEncoder()
        self.feature_importance: Optional[np.ndarray] = None
        self.is_trained = False

        if model_path and os.path.exists(model_path):
            self.load(model_path)

    def train(self, features: np.ndarray, labels: List[str]) -> Dict[str, float]:
        y = self.label_encoder.fit_transform(labels)
        n_classes = len(self.label_encoder.classes_)

        n_estimators = max(50, min(200, int(features.shape[0] * 0.2)))
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max(5, min(20, features.shape[1] // 2)),
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        )
        self.model.fit(features, y)
        self.feature_importance = self.model.feature_importances_
        self.is_trained = True

        y_pred = self.model.predict(features)
        accuracy = float(np.mean(y_pred == y))
        return {"accuracy": accuracy, "n_classes": n_classes}

    def predict(self, features: np.ndarray) -> Tuple[List[str], List[float], List[List[float]]]:
        if not self.is_trained or self.model is None:
            raise RuntimeError("Model not trained. Call train() first.")

        y_pred = self.model.predict(features)
        y_proba = self.model.predict_proba(features)

        predictions = self.label_encoder.inverse_transform(y_pred).tolist()
        confidences = [float(np.max(p)) for p in y_proba]
        probabilities = [p.tolist() for p in y_proba]

        return predictions, confidences, probabilities

    def get_feature_importance(self, feature_names: List[str]) -> List[Dict[str, float]]:
        if self.feature_importance is None:
            return []
        indices = np.argsort(self.feature_importance)[::-1]
        return [
            {"feature": feature_names[i], "importance": float(self.feature_importance[i])}
            for i in indices
        ]

    def save(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({
            "model": self.model,
            "label_encoder": self.label_encoder,
            "feature_importance": self.feature_importance,
        }, path)

    def load(self, path: str):
        data = joblib.load(path)
        self.model = data["model"]
        self.label_encoder = data["label_encoder"]
        self.feature_importance = data["feature_importance"]
        self.is_trained = True
