import time
from collections import Counter
from typing import List, Dict, Any
import numpy as np
from sklearn.metrics import confusion_matrix

class MetricsService:
    def __init__(self):
        self.predictions: List[Dict] = []
        self.y_true = []
        self.y_pred = []
        self.confidences = []
        self.start_time = time.time()

    def log_prediction(self, pred: str, confidence: float, actual: str = None):
        timestamp = time.time()
        self.predictions.append({
            "timestamp": timestamp,
            "pred": pred,
            "confidence": confidence,
            "actual": actual
        })
        self.confidences.append(confidence)
        
        if actual:
            self.y_true.append(actual)
            self.y_pred.append(pred)

    def get_summary(self) -> Dict[str, Any]:
        total = len(self.predictions)
        if total == 0:
            return {
                "total_predictions": 0,
                "avg_confidence": 0,
                "uptime_seconds": int(time.time() - self.start_time),
                "label_distribution": {},
                "recent_activity": []
            }

        avg_conf = sum(self.confidences) / total
        labels = [p["pred"] for p in self.predictions]
        dist = dict(Counter(labels))
        recent = self.predictions[-5:] if total > 5 else self.predictions

        return {
            "total_predictions": total,
            "avg_confidence": round(avg_conf, 4),
            "uptime_seconds": int(time.time() - self.start_time),
            "label_distribution": dist,
            "recent_activity": [
                {"label": r["pred"], "conf": round(r["confidence"], 2), "time": int(r["timestamp"])} 
                for r in recent
            ]
        }

    def get_confusion_matrix(self):
        if not self.y_true or not self.y_pred:
            return {"labels": [], "matrix": []}
            
        labels = sorted(list(set(self.y_true + self.y_pred)))
        cm = confusion_matrix(self.y_true, self.y_pred, labels=labels)
        
        return {
            "labels": labels,
            "matrix": cm.tolist()
        }

    def get_confidence_stats(self):
        if not self.confidences:
            return {"bins": [], "counts": []}
            
        # Create 10 bins from 0 to 1
        hist, bin_edges = np.histogram(self.confidences, bins=10, range=(0, 1))
        return {
            "bins": [round(float(b), 1) for b in bin_edges[:-1]],
            "counts": hist.tolist()
        }

metrics_service = MetricsService()
