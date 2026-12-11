import os
import math
import logging
from datetime import datetime, timedelta
import joblib
import pandas as pd
from app.duration_prediction.schemas import DurationPredictRequest, DurationPredictResponse

logger = logging.getLogger("qaos_oms_ai_engine.duration")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "duration_model.joblib")


class DurationPredictionService:
    def __init__(self):
        self.model = None
        self.model_version = "baseline-heuristic-v0"
        self._load_model()

    def _load_model(self):
        if not os.path.exists(MODEL_PATH):
            logger.warning(f"File model tidak ditemukan di: {MODEL_PATH}")
            return

        try:
            loaded = joblib.load(MODEL_PATH)
            if isinstance(loaded, dict) and "model" in loaded:
                self.model = loaded["model"]
                self.model_version = "gradient-boosting-tuned-v1"
            else:
                self.model = loaded
                self.model_version = "sklearn-regressor-v1"
            logger.info(f"Berhasil memuat model ML: {self.model_version}")
        except Exception as e:
            logger.error(f"Gagal memuat model ML dari {MODEL_PATH}: {e}")
            self.model = None

    def _normalize_product_type(self, raw_product: str) -> str:
        cleaned = (raw_product or "Kaos").strip()
        mapping = {
            "kaos oblong": "Kaos",
            "kaos": "Kaos",
            "polo shirt": "Kaos Polo",
            "kaos polo": "Kaos Polo",
            "polo": "Kaos Polo",
            "jersey": "Jersey",
            "topi": "Topi",
            "tote bag": "Tote Bag Velcro",
            "tote bag velcro": "Tote Bag Velcro",
            "tote bag zipper": "Tote Bag Zipper",
        }
        return mapping.get(cleaned.lower(), cleaned)

    def _normalize_custom_method(self, raw_method: str) -> str:
        if not raw_method or not raw_method.strip():
            return "Sablon DTF"
        cleaned = raw_method.strip()
        lower = cleaned.lower()
        if any(k in lower for k in ["glow", "bludru", "flock", "metallic", "polyflex"]):
            return "Sablon Polyflex Khusus"
        if lower in ["sablon", "sablon dtf", "dtf"]:
            return "Sablon DTF"
        if lower in ["bordir", "bordir komputer"]:
            return "Bordir Komputer"
        if lower in ["uv", "sablon uv"]:
            return "Sablon UV"
        return cleaned

    def _normalize_order_priority(self, raw_priority: str) -> str:
        cleaned = (raw_priority or "Normal").strip().lower()
        if cleaned in ["mendesak", "urgent", "express", "high"]:
            return "Mendesak"
        return "Normal"

    def _normalize_stock_status(self, raw_stock: str) -> str:
        cleaned = (raw_stock or "Ready").strip().lower()
        if cleaned in ["kosong", "out of stock", "empty", "indent"]:
            return "Kosong"
        return "Ready"

    def _extract_print_code(self, raw_notes: str) -> str:
        if not raw_notes or not str(raw_notes).strip():
            return "A1"
        return str(raw_notes).split(" - ")[0].strip()

    def _add_business_days(self, start_date: datetime, business_days: int) -> datetime:
        current = start_date
        added = 0
        while added < business_days:
            current += timedelta(days=1)
            if current.weekday() < 5:  # 0=Senin .. 4=Jumat
                added += 1
        return current

    def _heuristic_fallback(self, payload: DurationPredictRequest, total_qty: int) -> int:
        has_embroidery = any(
            "bordir" in (item.customization_type or "").lower()
            for item in payload.items
        )
        base_days = math.ceil(total_qty / 40) + (2 if has_embroidery else 1)
        return max(2, base_days)

    def predict(self, payload: DurationPredictRequest) -> DurationPredictResponse:
        total_qty = sum(
            size_item.quantity
            for item in payload.items
            for size_item in item.size_breakdown
        )

        if payload.order_date:
            try:
                start_date = datetime.strptime(payload.order_date, "%Y-%m-%d")
            except ValueError:
                start_date = datetime.now()
        else:
            start_date = datetime.now()

        active_version = self.model_version

        if self.model is not None:
            try:
                item_predictions = []
                for item in payload.items:
                    item_qty = sum(s.quantity for s in item.size_breakdown)
                    features_df = self._prepare_item_features(payload, item, item_qty, start_date)

                    pred = float(self.model.predict(features_df)[0])
                    if item_qty > 450:
                        pred += (item_qty - 450) / 50.0
                    item_predictions.append(pred)

                raw_pred = max(item_predictions)
                if len(payload.items) > 1:
                    raw_pred += 1.0

                estimated_days = max(1, math.ceil(raw_pred))
            except Exception as e:
                logger.error(f"Inferensi ML gagal, beralih ke heuristic fallback: {e}")
                estimated_days = self._heuristic_fallback(payload, total_qty)
                active_version = "baseline-heuristic-v0"
        else:
            estimated_days = self._heuristic_fallback(payload, total_qty)
            active_version = "baseline-heuristic-v0"

        completion_date = self._add_business_days(start_date, estimated_days).strftime("%Y-%m-%d")

        return DurationPredictResponse(
            estimated_days=estimated_days,
            estimated_completion_date=completion_date,
            total_quantity=total_qty,
            model_version=active_version,
        )

    def _prepare_item_features(
        self, payload: DurationPredictRequest, item, item_qty: int, start_date: datetime
    ) -> pd.DataFrame:
        product_type = self._normalize_product_type(item.product_type)
        material = (item.material or "Cotton Combed 30s").strip()
        custom_method = self._normalize_custom_method(item.customization_type)
        print_config_code = self._extract_print_code(item.customization_code)

        stock_status = self._normalize_stock_status(payload.stock_status)
        order_priority = self._normalize_order_priority(payload.order_priority)

        return pd.DataFrame([{
            "product_type": product_type,
            "material": material,
            "custom_method": custom_method,
            "print_config_code": print_config_code,
            "total_qty": int(item_qty),
            "order_month": int(start_date.month),
            "stock_status": stock_status,
            "order_priority": order_priority,
        }])


prediction_service = DurationPredictionService()