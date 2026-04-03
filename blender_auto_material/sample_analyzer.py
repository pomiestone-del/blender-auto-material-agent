from __future__ import annotations

from pathlib import Path

from .errors import SampleHasNoMaterialError
from .models import AnalysisResult, MaterialSlotData


class SampleAnalyzer:
    """
    Note: This class is intentionally bpy-light.
    In production, caller should provide extracted slot records from adapter layer.
    """

    def analyze_file(self, file_path: str, slots: list[MaterialSlotData] | None = None) -> AnalysisResult:
        source = Path(file_path).stem
        slot_data = slots or []
        if not slot_data:
            raise SampleHasNoMaterialError(f"Sample has no material slots: {file_path}")
        return AnalysisResult(source_model=source, slots=slot_data)

    def detect_normal_maps(self, material_slots: list[MaterialSlotData]) -> list[str]:
        normal_paths: list[str] = []
        for slot in material_slots:
            for tex in slot.texture_paths:
                lowered = tex.lower()
                if any(k in lowered for k in ("_normal", "_nrm", "_nor")):
                    normal_paths.append(tex)
        return normal_paths
