import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.dummy import DummyClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os


class GrowthStageEstimator:
    def __init__(self, model_path: Optional[str] = None):
        self.model: Optional[object] = None
        self.label_encoder = LabelEncoder()
        self.is_trained = False

        if model_path and os.path.exists(model_path):
            self.load(model_path)

    def _extract_window_features(self, ndvi_window: np.ndarray, ndmi_window: np.ndarray) -> np.ndarray:
        ndvi_valid = ndvi_window[~np.isnan(ndvi_window)]
        ndmi_valid = ndmi_window[~np.isnan(ndmi_window)]

        feats = []
        feats.append(float(np.nanmean(ndvi_window)))
        feats.append(float(np.nanstd(ndvi_window)))
        feats.append(float(np.nanmax(ndvi_window)))
        feats.append(float(np.nanmin(ndvi_window)))
        feats.append(float(np.nanmean(ndmi_window)))
        feats.append(float(np.nanstd(ndmi_window)))
        feats.append(float(np.nanmax(ndmi_window)))
        feats.append(float(np.nanmin(ndmi_window)))
        feats.append(float(np.nanmean(ndvi_window) - np.nanmean(ndmi_window)))
        feats.append(float(np.count_nonzero(~np.isnan(ndvi_window)) / len(ndvi_window)))
        feats.append(float(np.nanmean(np.diff(ndvi_window))) if len(ndvi_window) > 1 and np.any(~np.isnan(ndvi_window[1:]) & ~np.isnan(ndvi_window[:-1])) else 0.0)
        feats = [0.0 if np.isnan(f) else f for f in feats]

        return np.array(feats)

    def train(self, features: np.ndarray, stage_labels: np.ndarray) -> Dict[str, object]:
        unique = np.unique(stage_labels)
        if len(unique) < 2:
            self.label_encoder.fit(unique)
            self.model = DummyClassifier(strategy="constant", constant=0, random_state=42)
            self.model.fit(features, np.zeros(len(features), dtype=int))
            self.is_trained = True
            return {"accuracy": 1.0, "n_classes": 1, "warning": "single_class"}

        y = self.label_encoder.fit_transform(stage_labels)

        self.model = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=4,
            min_samples_split=10,
            min_samples_leaf=5,
            learning_rate=0.1,
            random_state=42,
        )
        self.model.fit(features, y)
        self.is_trained = True

        y_pred = self.model.predict(features)
        accuracy = float(np.mean(y_pred == y))
        return {"accuracy": accuracy}

    def predict(self, features: np.ndarray) -> Tuple[List[str], List[float]]:
        if not self.is_trained or self.model is None:
            raise RuntimeError("Model not trained. Call train() first.")

        y_pred = self.model.predict(features)
        y_proba = self.model.predict_proba(features)

        predictions = self.label_encoder.inverse_transform(y_pred).tolist()
        confidences = [float(np.max(p)) for p in y_proba]

        return predictions, confidences

    def predict_single(
        self,
        ndvi_observed: List[Optional[float]],
        ndmi_observed: List[Optional[float]],
    ) -> Tuple[str, float]:
        ndvi_arr = np.array([v if v is not None else np.nan for v in ndvi_observed])
        ndmi_arr = np.array([v if v is not None else np.nan for v in ndmi_observed])

        window = min(30, len(ndvi_arr))
        ndvi_window = ndvi_arr[-window:] if len(ndvi_arr) >= window else ndvi_arr
        ndmi_window = ndmi_arr[-window:] if len(ndmi_arr) >= window else ndmi_arr

        features = self._extract_window_features(ndvi_window, ndmi_window).reshape(1, -1)
        pred, conf = self.predict(features)
        return pred[0], conf[0]

    def save(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({
            "model": self.model,
            "label_encoder": self.label_encoder,
        }, path)

    def load(self, path: str):
        data = joblib.load(path)
        self.model = data["model"]
        self.label_encoder = data["label_encoder"]
        self.is_trained = True
