from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import uuid

from .models import (
    IncompatibleNodeInfo,
    MaterialRule,
    ModelApplyResult,
    ModelSnapshot,
    SlotSnapshot,
    Snapshot,
)

try:
    import bpy  # type: ignore
except Exception:  # noqa: BLE001
    bpy = None


class BpyBlenderSceneAdapter:
    """
    Lightweight bpy adapter for headless batch flow.
    This v1 implementation focuses on stability over full feature coverage.
    """

    def _ensure_bpy(self) -> None:
        if bpy is None:
            raise RuntimeError("bpy is not available. Run under Blender with --python.")

    def list_object_names(self, file_path: str) -> list[str]:
        self._ensure_bpy()
        self._load_file(file_path)
        return [obj.name for obj in bpy.data.objects if obj.type == "MESH"]

    def apply_material_rule(self, file_path: str, obj_name: str, rule: MaterialRule) -> ModelApplyResult:
        self._ensure_bpy()
        self._load_file(file_path)
        meshes = [obj for obj in bpy.data.objects if obj.type == "MESH"]
        if not meshes:
            return ModelApplyResult(
                obj_name=obj_name,
                status="skipped",
                skipped_slots=[],
                uv_fallback_used=False,
                error_message="No mesh objects found",
            )

        skipped_slots: list[int] = []
        uv_fallback_used = False
        for mesh_obj in meshes:
            mats = mesh_obj.data.materials
            for slot_rule in rule.slots:
                if slot_rule.slot_index >= len(mats):
                    skipped_slots.append(slot_rule.slot_index)
                    continue
                mat = bpy.data.materials.get(slot_rule.material_name)
                if mat is None:
                    mat = bpy.data.materials.new(name=slot_rule.material_name)
                    mat.use_nodes = True
                mats[slot_rule.slot_index] = mat
                if mesh_obj.data.uv_layers and slot_rule.uv_map_name not in mesh_obj.data.uv_layers:
                    uv_fallback_used = True

        status = "success" if not skipped_slots else "skipped"
        return ModelApplyResult(
            obj_name=obj_name,
            status=status,
            skipped_slots=sorted(set(skipped_slots)),
            uv_fallback_used=uv_fallback_used,
            error_message=None,
        )

    def save_processed(self, file_path: str, output_dir: str, export_glb: bool = False) -> str:
        self._ensure_bpy()
        in_path = Path(file_path)
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        if export_glb:
            out = out_dir / f"{in_path.stem}.glb"
            bpy.ops.export_scene.gltf(filepath=out.as_posix(), export_format="GLB")
            return str(out)
        out = out_dir / f"{in_path.stem}.blend"
        bpy.ops.wm.save_as_mainfile(filepath=out.as_posix())
        return str(out)

    def take_snapshot(self, obj_names: list[str]) -> Snapshot:
        self._ensure_bpy()
        models: list[ModelSnapshot] = []
        targets = [obj for obj in bpy.data.objects if obj.type == "MESH"]
        if obj_names:
            targets = [obj for obj in targets if obj.name in obj_names]
        for obj in targets:
            slots: list[SlotSnapshot] = []
            for idx, mat in enumerate(obj.data.materials):
                slots.append(
                    SlotSnapshot(
                        slot_index=idx,
                        material_name=mat.name if mat else None,
                        node_tree_data=None,
                    )
                )
            models.append(ModelSnapshot(obj_name=obj.name, slots=slots))
        return Snapshot(
            batch_id=str(uuid.uuid4()),
            created_at=datetime.now(timezone.utc).isoformat(),
            models=models,
        )

    def restore_snapshot(self, snapshot: Snapshot) -> dict:
        self._ensure_bpy()
        restored = 0
        for model in snapshot.models:
            obj = bpy.data.objects.get(model.obj_name)
            if obj is None or obj.type != "MESH":
                continue
            mats = obj.data.materials
            for slot in model.slots:
                while slot.slot_index >= len(mats):
                    mats.append(None)
                mats[slot.slot_index] = bpy.data.materials.get(slot.material_name) if slot.material_name else None
            restored += 1
        return {"restored": restored}

    def scan_incompatible_nodes(self, target_names: list[str]) -> list[IncompatibleNodeInfo]:
        self._ensure_bpy()
        incompatible = {
            "ShaderNodeGroup",
            "ShaderNodeSubsurfaceScattering",
            "ShaderNodeBsdfAnisotropic",
            "ShaderNodeBsdfVelvet",
            "ShaderNodeBsdfHair",
            "ShaderNodeBsdfHairPrincipled",
        }
        rows: list[IncompatibleNodeInfo] = []
        for mat in bpy.data.materials:
            if not mat.use_nodes or mat.node_tree is None:
                continue
            for node in mat.node_tree.nodes:
                if node.bl_idname in incompatible:
                    rows.append(
                        IncompatibleNodeInfo(
                            obj_name="*",
                            material_name=mat.name,
                            node_name=node.name,
                            node_type=node.bl_idname,
                            can_auto_convert=False,
                            skip_reason="v1 scanner only; conversion not yet implemented",
                        )
                    )
        return rows

    def _load_file(self, file_path: str) -> None:
        path = Path(file_path)
        posix_path = path.as_posix()
        suffix = path.suffix.lower()
        if suffix == ".blend":
            bpy.ops.wm.open_mainfile(filepath=posix_path)
        elif suffix == ".fbx":
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.fbx(filepath=posix_path)
        elif suffix == ".obj":
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.wm.obj_import(filepath=posix_path)
        elif suffix in {".glb", ".gltf"}:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=posix_path)
        else:
            raise ValueError(f"Unsupported file type: {suffix}")
