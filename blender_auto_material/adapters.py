from __future__ import annotations

from pathlib import Path
from typing import Protocol

from .models import IncompatibleNodeInfo, MaterialRule, ModelApplyResult, Snapshot


SUPPORTED_EXTS = {".blend", ".fbx", ".obj", ".glb", ".gltf"}


class BlenderSceneAdapter(Protocol):
    def list_object_names(self, file_path: str) -> list[str]: ...

    def apply_material_rule(self, file_path: str, obj_name: str, rule: MaterialRule) -> ModelApplyResult: ...

    def save_processed(self, file_path: str, output_dir: str, export_glb: bool = False) -> str: ...

    def take_snapshot(self, obj_names: list[str]) -> Snapshot: ...

    def restore_snapshot(self, snapshot: Snapshot) -> dict: ...

    def scan_incompatible_nodes(self, target_names: list[str]) -> list[IncompatibleNodeInfo]: ...


def collect_model_files(input_path: str) -> list[str]:
    path = Path(input_path)
    if path.is_file():
        return [str(path)] if path.suffix.lower() in SUPPORTED_EXTS else []
    if path.is_dir():
        files = [str(p) for p in path.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS]
        return sorted(files)
    return []
