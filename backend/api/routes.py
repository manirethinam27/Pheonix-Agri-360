import json
import os
import logging
import numpy as np
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from ..simulator.generator import DatasetGenerator, SeasonData
from ..ml.feature_engineering import FeatureEngineer
from ..ml.classifier import CropClassifier
from ..ml.stage_estimator import GrowthStageEstimator
from ..ml.metrics import MetricsCalculator
from ..advisory.irrigation import IrrigationAdvisor
from .schemas import (
    SimulateRequest, ClassifyRequest, StageRequest,
    AdvisoryRequest, SeasonResponse, MetricsResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter()

_current_season: Optional[SeasonData] = None
_classifier: Optional[CropClassifier] = None
_stage_estimator: Optional[GrowthStageEstimator] = None
_advisor: Optional[IrrigationAdvisor] = None
_prev_metrics: Optional[dict] = None


def get_current_season() -> SeasonData:
    global _current_season
    if _current_season is None:
        gen = DatasetGenerator(num_plots=100)
        _current_season = gen.generate_season()
    return _current_season


@router.get("/simulate")
async def simulate_get(
    num_plots: int = Query(100, ge=10, le=5000),
    random_seed: int = Query(42, ge=0),
    noise_sigma: float = Query(0.02, ge=0.001, le=0.2),
    cloud_probability: float = Query(0.3, ge=0.0, le=1.0),
    stress_severity: float = Query(0.6, ge=0.0, le=1.0),
    revisit_interval: int = Query(5, ge=1, le=30),
    weather_intensity: float = Query(1.0, ge=0.1, le=3.0),
):
    global _current_season, _classifier, _stage_estimator, _advisor, _prev_metrics
    try:
        gen = DatasetGenerator(
            num_plots=num_plots,
            random_seed=random_seed,
            noise_sigma=noise_sigma,
            cloud_probability=cloud_probability,
            stress_severity=stress_severity,
            revisit_interval=revisit_interval,
            weather_intensity=weather_intensity,
        )
        _current_season = gen.generate_season()
        _classifier = None
        _stage_estimator = None
        _advisor = None
        _prev_metrics = None

        output_dir = os.path.join(os.path.dirname(__file__), "..", "output")
        gen.save_season(_current_season, output_dir)

        crops = [p["crop"] for p in _current_season.plots]
        crop_counts = {}
        for c in crops:
            crop_counts[c] = crop_counts.get(c, 0) + 1

        avg_ndvi = 0.0
        avg_ndmi = 0.0
        stress_count = 0
        for p in _current_season.plots:
            ndvi_clean = p.get("ndvi_clean", [])
            ndmi_clean = p.get("ndmi_clean", [])
            stress_truth = p.get("stress_truth", [])
            if ndvi_clean:
                avg_ndvi += max(ndvi_clean)
            if ndmi_clean:
                avg_ndmi += max(ndmi_clean)
            if stress_truth and any(v > 0.5 for v in stress_truth):
                stress_count += 1

        num_plots = len(_current_season.plots)
        if num_plots > 0:
            avg_ndvi /= num_plots
            avg_ndmi /= num_plots

        return {
            "status": "success",
            "season_id": _current_season.season_id,
            "created_at": _current_season.created_at,
            "num_plots": num_plots,
            "config": _current_season.config,
            "summary": {
                "crop_distribution": crop_counts,
                "avg_ndvi": round(avg_ndvi, 4),
                "avg_ndmi": round(avg_ndmi, 4),
                "plots_under_stress": stress_count,
                "total_plots": num_plots,
            },
        }
    except Exception as e:
        logger.exception("Simulation failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/classify")
async def classify(req: ClassifyRequest):
    global _classifier, _current_season
    season = get_current_season()

    try:
        fe = FeatureEngineer()
        features = fe.extract_features_batch(season.plots)
        feature_names = fe.get_feature_names()

        labels = [p["crop"] for p in season.plots]

        if _classifier is None:
            _classifier = CropClassifier()
            train_result = _classifier.train(features, labels)
        else:
            train_result = {"accuracy": 0.0}

        plot_ids = req.plot_ids if req.plot_ids else [p["plot_id"] for p in season.plots]
        indices = [p["plot_id"] for p in season.plots]

        target_indices = []
        target_plot_ids = []
        for pid in plot_ids:
            if pid in indices:
                target_indices.append(indices.index(pid))
                target_plot_ids.append(pid)

        if not target_indices:
            raise HTTPException(status_code=400, detail="No valid plot IDs provided")

        X = features[target_indices]
        predictions, confidences, probabilities = _classifier.predict(X)
        importance = _classifier.get_feature_importance(feature_names)

        y_true = [labels[i] for i in target_indices]
        metrics = MetricsCalculator.classification_metrics(y_true, predictions, probabilities)

        return {
            "predictions": [
                {"plot_id": pid, "predicted": pred, "confidence": conf, "actual": true}
                for pid, pred, conf, true in zip(target_plot_ids, predictions, confidences, y_true)
            ],
            "metrics": metrics,
            "feature_importance": importance[:20],
            "train_accuracy": train_result.get("accuracy", 0.0),
        }
    except Exception as e:
        logger.exception("Classification failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stage")
async def estimate_stage(req: StageRequest):
    global _stage_estimator, _current_season
    season = get_current_season()

    try:
        from ..simulator.growth_stage import GrowthStageGenerator as GSG

        plot_ids = req.plot_ids if req.plot_ids else [p["plot_id"] for p in season.plots]
        indices = [p["plot_id"] for p in season.plots]

        target_indices = []
        target_plot_ids = []
        for pid in plot_ids:
            if pid in indices:
                target_indices.append(indices.index(pid))
                target_plot_ids.append(pid)

        if not target_indices:
            raise HTTPException(status_code=400, detail="No valid plot IDs provided")

        window = 30
        X_stage = []
        y_stage_true = []
        for i in target_indices:
            plot = season.plots[i]
            ndvi = plot.get("ndvi_observed", [])
            ndmi = plot.get("ndmi_observed", [])
            ndvi_arr = [v if v is not None else float("nan") for v in ndvi[-window:]] if len(ndvi) >= window else [v if v is not None else float("nan") for v in ndvi]
            ndmi_arr = [v if v is not None else float("nan") for v in ndmi[-window:]] if len(ndmi) >= window else [v if v is not None else float("nan") for v in ndmi]

            ndvi_np = np.array(ndvi_arr, dtype=np.float64)
            ndmi_np = np.array(ndmi_arr, dtype=np.float64)

            feats = []
            feats.append(float(np.nanmean(ndvi_np)))
            feats.append(float(np.nanstd(ndvi_np)))
            feats.append(float(np.nanmax(ndvi_np)))
            feats.append(float(np.nanmin(ndvi_np)))
            feats.append(float(np.nanmean(ndmi_np)))
            feats.append(float(np.nanstd(ndmi_np)))
            feats.append(float(np.nanmax(ndmi_np)))
            feats.append(float(np.nanmin(ndmi_np)))
            feats.append(float(np.count_nonzero(~np.isnan(ndvi_np)) / len(ndvi_np)))
            feats = [0.0 if np.isnan(f) else f for f in feats]
            X_stage.append(feats)

            stage_idx = plot.get("stage_indices", [])
            truth_stage = GSG.int_to_stage(stage_idx[-1]) if stage_idx else "Vegetative"
            y_stage_true.append(truth_stage)

        X_stage = np.array(X_stage)
        y_stage_true_arr = np.array(y_stage_true)

        if _stage_estimator is None:
            _stage_estimator = GrowthStageEstimator()
            _stage_estimator.train(X_stage, y_stage_true_arr)

        predictions, confidences = _stage_estimator.predict(X_stage)

        stage_metrics = MetricsCalculator.classification_metrics(y_stage_true, predictions)

        correct = sum(1 for t, p in zip(y_stage_true, predictions) if t == p)
        stage_accuracy = correct / len(predictions) if predictions else 0.0

        return {
            "predictions": [
                {"plot_id": pid, "predicted": pred, "confidence": conf, "actual": true}
                for pid, pred, conf, true in zip(target_plot_ids, predictions, confidences, y_stage_true)
            ],
            "metrics": stage_metrics,
            "accuracy": stage_accuracy,
        }
    except Exception as e:
        logger.exception("Stage estimation failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/advisory")
async def get_advisory(req: AdvisoryRequest):
    global _advisor, _current_season, _classifier, _stage_estimator

    season = get_current_season()

    try:
        plot_ids = req.plot_ids if req.plot_ids else [p["plot_id"] for p in season.plots]
        indices = [p["plot_id"] for p in season.plots]

        target_indices = []
        for pid in plot_ids:
            if pid in indices:
                target_indices.append(indices.index(pid))

        if not target_indices:
            raise HTTPException(status_code=400, detail="No valid plot IDs provided")

        target_plots = [season.plots[i] for i in target_indices]

        fe = FeatureEngineer()
        features = fe.extract_features_batch(target_plots)

        if _classifier is None:
            _classifier = CropClassifier()
            all_labels = [p["crop"] for p in season.plots]
            all_features = fe.extract_features_batch(season.plots)
            _classifier.train(all_features, all_labels)

        pred_crops, _, _ = _classifier.predict(features)

        from ..simulator.growth_stage import GrowthStageGenerator as GSG
        window = 30
        X_stage = []
        for plot in target_plots:
            ndvi = plot.get("ndvi_observed", [])
            ndmi = plot.get("ndmi_observed", [])
            ndvi_arr = [v if v is not None else float("nan") for v in ndvi[-window:]] if len(ndvi) >= window else [v if v is not None else float("nan") for v in ndvi]
            ndmi_arr = [v if v is not None else float("nan") for v in ndmi[-window:]] if len(ndmi) >= window else [v if v is not None else float("nan") for v in ndmi]
            ndvi_np = np.array(ndvi_arr, dtype=np.float64)
            ndmi_np = np.array(ndmi_arr, dtype=np.float64)
            feats = [
                float(np.nanmean(ndvi_np)), float(np.nanstd(ndvi_np)),
                float(np.nanmax(ndvi_np)), float(np.nanmin(ndvi_np)),
                float(np.nanmean(ndmi_np)), float(np.nanstd(ndmi_np)),
                float(np.nanmax(ndmi_np)), float(np.nanmin(ndmi_np)),
                float(np.count_nonzero(~np.isnan(ndvi_np)) / len(ndvi_np)),
            ]
            feats = [0.0 if np.isnan(f) else f for f in feats]
            X_stage.append(feats)
        X_stage = np.array(X_stage)

        if _stage_estimator is None or not _stage_estimator.is_trained:
            _stage_estimator = GrowthStageEstimator()
            all_stage_labels = []
            for plot in target_plots:
                si = plot.get("stage_indices", [])
                all_stage_labels.append(GSG.int_to_stage(si[-1]) if si else "Vegetative")
            logger.info(f"Training stage estimator with {len(all_stage_labels)} samples, labels={set(all_stage_labels)}")
            result = _stage_estimator.train(X_stage, np.array(all_stage_labels))
            logger.info(f"Stage estimator train result: {result}")

        pred_stages, _ = _stage_estimator.predict(X_stage)

        if _advisor is None:
            _advisor = IrrigationAdvisor()

        advisories = _advisor.generate_plot_advisories(target_plots, pred_crops, pred_stages)
        adv_metrics = _advisor.evaluate_advisories(advisories, target_plots)

        return {
            "advisories": advisories,
            "metrics": adv_metrics,
        }
    except Exception as e:
        _stage_estimator = None
        logger.exception("Advisory generation failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_metrics():
    global _current_season, _prev_metrics
    season = get_current_season()

    try:
        fe = FeatureEngineer()
        features = fe.extract_features_batch(season.plots)
        labels = [p["crop"] for p in season.plots]

        classifier = CropClassifier()
        classifier.train(features, labels)
        predictions, confidences, probabilities = classifier.predict(features)
        crop_metrics = MetricsCalculator.classification_metrics(labels, predictions, probabilities)

        from ..simulator.growth_stage import GrowthStageGenerator as GSG
        window = 30
        X_stage = []
        y_stage = []
        for plot in season.plots:
            ndvi = plot.get("ndvi_observed", [])
            ndmi = plot.get("ndmi_observed", [])
            ndvi_arr = [v if v is not None else float("nan") for v in ndvi[-window:]] if len(ndvi) >= window else [v if v is not None else float("nan") for v in ndvi]
            ndmi_arr = [v if v is not None else float("nan") for v in ndmi[-window:]] if len(ndmi) >= window else [v if v is not None else float("nan") for v in ndmi]
            ndvi_np = np.array(ndvi_arr, dtype=np.float64)
            ndmi_np = np.array(ndmi_arr, dtype=np.float64)
            feats = [
                float(np.nanmean(ndvi_np)), float(np.nanstd(ndvi_np)),
                float(np.nanmax(ndvi_np)), float(np.nanmin(ndvi_np)),
                float(np.nanmean(ndmi_np)), float(np.nanstd(ndmi_np)),
                float(np.nanmax(ndmi_np)), float(np.nanmin(ndmi_np)),
                float(np.count_nonzero(~np.isnan(ndvi_np)) / len(ndvi_np)),
            ]
            feats = [0.0 if np.isnan(f) else f for f in feats]
            X_stage.append(feats)
            si = plot.get("stage_indices", [])
            y_stage.append(GSG.int_to_stage(si[-1]) if si else "Vegetative")

        X_stage = np.array(X_stage)
        stage_est = GrowthStageEstimator()
        stage_est.train(X_stage, np.array(y_stage))
        stage_preds, stage_confs = stage_est.predict(X_stage)
        stage_metrics = MetricsCalculator.classification_metrics(y_stage, stage_preds)

        advisor = IrrigationAdvisor()
        pred_crops, _, _ = classifier.predict(features)
        pred_stages, _ = stage_est.predict(X_stage)
        advisories = advisor.generate_plot_advisories(season.plots, pred_crops, pred_stages)
        adv_metrics = advisor.evaluate_advisories(advisories, season.plots)

        noise_robustness = []
        for noise in [0.01, 0.02, 0.05, 0.08, 0.1]:
            try:
                test_gen = DatasetGenerator(
                    num_plots=100, random_seed=42,
                    noise_sigma=noise, cloud_probability=0.3,
                    stress_severity=0.3, revisit_interval=5,
                )
                test_season = test_gen.generate_season()
                test_feats = fe.extract_features_batch(test_season.plots)
                test_labels = [p["crop"] for p in test_season.plots]
                test_clf = CropClassifier()
                test_clf.train(test_feats, test_labels)
                test_preds, _, _ = test_clf.predict(test_feats)
                acc = sum(1 for t, p in zip(test_labels, test_preds) if t == p) / len(test_labels)
                noise_robustness.append({"noise": noise, "accuracy": acc})
            except Exception:
                noise_robustness.append({"noise": noise, "accuracy": 0.0})

        cloud_robustness = []
        for cp in [0.1, 0.3, 0.5, 0.7, 0.9]:
            try:
                test_gen = DatasetGenerator(
                    num_plots=100, random_seed=42,
                    noise_sigma=0.02, cloud_probability=cp,
                    stress_severity=0.3, revisit_interval=5,
                )
                test_season = test_gen.generate_season()
                test_feats = fe.extract_features_batch(test_season.plots)
                test_labels = [p["crop"] for p in test_season.plots]
                test_clf = CropClassifier()
                test_clf.train(test_feats, test_labels)
                test_preds, _, _ = test_clf.predict(test_feats)
                acc = sum(1 for t, p in zip(test_labels, test_preds) if t == p) / len(test_labels)
                cloud_robustness.append({"cloud_probability": cp, "accuracy": acc})
            except Exception:
                cloud_robustness.append({"cloud_probability": cp, "accuracy": 0.0})

        result = {
            "crop_metrics": crop_metrics,
            "stage_metrics": stage_metrics,
            "advisory_metrics": adv_metrics,
            "config": season.config,
            "noise_robustness": noise_robustness,
            "cloud_robustness": cloud_robustness,
        }

        _prev_metrics = result
        return result
    except Exception as e:
        logger.exception("Metrics computation failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/plots")
async def get_plots():
    season = get_current_season()
    try:
        summaries = []
        for p in season.plots:
            ndvi_obs = p.get("ndvi_observed", [])
            ndvi_clean = p.get("ndvi_clean", [])
            stress = p.get("stress_daily", [])

            ndvi_valid = [v for v in ndvi_obs if v is not None]
            summaries.append({
                "plot_id": p["plot_id"],
                "crop": p["crop"],
                "variety": p["variety"],
                "soil": p["soil"],
                "coordinates": p["coordinates"],
                "planting_date": p["planting_date"],
                "duration": p["duration"],
                "current_ndvi": round(ndvi_valid[-1], 4) if ndvi_valid else 0.0,
                "max_ndvi": round(max(ndvi_clean), 4) if ndvi_clean else 0.0,
                "stress_level": round(max(stress), 4) if stress else 0.0,
                "num_obs": sum(1 for v in ndvi_obs if v is not None),
                "total_days": len(ndvi_obs),
            })
        return {"plots": summaries, "total": len(summaries)}
    except Exception as e:
        logger.exception("Failed to get plots")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/plot/{plot_id}")
async def get_plot(plot_id: int):
    season = get_current_season()
    try:
        for p in season.plots:
            if p["plot_id"] == plot_id:
                return p
        raise HTTPException(status_code=404, detail=f"Plot {plot_id} not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Failed to get plot")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download")
async def download_dataset():
    season = get_current_season()
    try:
        output_dir = os.path.join(os.path.dirname(__file__), "..", "output")
        gen = DatasetGenerator()
        path = gen.save_season(season, output_dir)
        return FileResponse(
            path,
            media_type="application/json",
            filename=f"{season.season_id}.json",
        )
    except Exception as e:
        logger.exception("Download failed")
        raise HTTPException(status_code=500, detail=str(e))
