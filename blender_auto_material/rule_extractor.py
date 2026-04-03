from __future__ import annotations

from difflib import SequenceMatcher
import re

from .models import AnalysisResult, MaterialRule, SlotRule


def _tokenize(name: str) -> set[str]:
    parts = re.split(r"[^a-zA-Z0-9]+", name.lower())
    return {p for p in parts if p}


def slot_similarity(name_a: str, name_b: str) -> float:
    if name_a == name_b:
        return 1.0
    edit_like = SequenceMatcher(None, name_a.lower(), name_b.lower()).ratio()
    ta = _tokenize(name_a)
    tb = _tokenize(name_b)
    if not ta and not tb:
        overlap = 1.0
    elif not ta or not tb:
        overlap = 0.0
    else:
        overlap = len(ta.intersection(tb)) / len(ta.union(tb))
    return 0.5 * edit_like + 0.5 * overlap


class RuleExtractor:
    def extract(self, analysis: AnalysisResult, use_semantic_match: bool = False) -> MaterialRule:
        slots = [
            SlotRule(
                slot_index=s.slot_index,
                slot_name=s.slot_name,
                material_name=s.material_name,
                texture_paths=s.texture_paths,
                uv_map_name=s.uv_map_name,
                is_normal_map=[self._is_normal_path(p) for p in s.texture_paths],
            )
            for s in analysis.slots
        ]
        return MaterialRule.create(
            source_model=analysis.source_model,
            use_semantic_match=use_semantic_match,
            slots=slots,
        )

    def match_slots_semantic(
        self, rule_slots: list[SlotRule], target_slots: list[str], threshold: float = 0.6
    ) -> dict[int, int]:
        mapping: dict[int, int] = {}
        used_targets: set[int] = set()
        for i, rule in enumerate(rule_slots):
            best_idx = None
            best_score = -1.0
            for j, target in enumerate(target_slots):
                if j in used_targets:
                    continue
                score = slot_similarity(rule.slot_name, target)
                if score > best_score:
                    best_score = score
                    best_idx = j
            if best_idx is not None and best_score >= threshold:
                mapping[i] = best_idx
                used_targets.add(best_idx)
            elif i < len(target_slots) and i not in used_targets:
                mapping[i] = i
                used_targets.add(i)
        return mapping

    @staticmethod
    def _is_normal_path(path: str) -> bool:
        lowered = path.lower()
        return any(k in lowered for k in ("_normal", "_nrm", "_nor"))
