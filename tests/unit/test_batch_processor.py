from blender_auto_material.batch_processor import BatchProcessor
from blender_auto_material.logger import Logger
from blender_auto_material.models import MaterialRule, ModelApplyResult, Snapshot
from blender_auto_material.snapshot_manager import SnapshotManager


class DummyAdapter:
    def apply_material_rule(self, file_path, obj_name, rule):
        return ModelApplyResult(
            obj_name=obj_name, status="success", skipped_slots=[], uv_fallback_used=False, error_message=None
        )

    def save_processed(self, file_path, output_dir, export_glb=False):
        return f"{output_dir}/{file_path}"

    def take_snapshot(self, obj_names):
        return Snapshot(batch_id="1", created_at="x", models=[])

    def restore_snapshot(self, snapshot):
        return {"restored": 0}

    def scan_incompatible_nodes(self, target_names):
        return []


def test_batch_report_stats(tmp_path):
    in_dir = tmp_path / "models"
    in_dir.mkdir()
    (in_dir / "a.obj").write_text("x", encoding="utf-8")
    (in_dir / "b.fbx").write_text("x", encoding="utf-8")
    out = tmp_path / "out"

    rule = MaterialRule(version="1.0", source_model="s", created_at="t", use_semantic_match=False, slots=[])
    adapter = DummyAdapter()
    manager = SnapshotManager(adapter)
    processor = BatchProcessor(rule, manager, Logger(), adapter, lambda *_: None)
    report = processor.execute([str(in_dir)], str(out))

    assert report.total == 2
    assert report.success_count + report.skipped_count + report.failed_count == report.total
    assert len(report.results) == report.total
