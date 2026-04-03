from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import uuid

from .adapters import BlenderSceneAdapter, collect_model_files
from .logger import Logger
from .models import BatchReport, MaterialRule, ModelApplyResult
from .snapshot_manager import SnapshotManager


class BatchProcessor:
    def __init__(
        self,
        rule: MaterialRule,
        snapshot_manager: SnapshotManager,
        logger: Logger,
        adapter: BlenderSceneAdapter,
        progress_callback,
    ):
        self._rule = rule
        self._snapshot_manager = snapshot_manager
        self._logger = logger
        self._adapter = adapter
        self._progress_callback = progress_callback

    def execute(self, input_paths: list[str], output_dir: str, export_glb: bool = False) -> BatchReport:
        files: list[str] = []
        for p in input_paths:
            files.extend(collect_model_files(p))
        files = sorted(set(files))

        Path(output_dir).mkdir(parents=True, exist_ok=True)
        batch_id = str(uuid.uuid4())
        results: list[ModelApplyResult] = []
        success = skipped = failed = 0
        total = len(files)

        # Snapshot is object-name based; this initial call is conservative.
        self._snapshot_manager.take_snapshot([])

        for idx, file_path in enumerate(files, start=1):
            obj_name = Path(file_path).name
            self._progress_callback(idx, total, obj_name)
            try:
                apply_result = self._adapter.apply_material_rule(file_path, obj_name, self._rule)
                self._adapter.save_processed(file_path, output_dir, export_glb=export_glb)
            except Exception as exc:  # noqa: BLE001
                failed += 1
                self._logger.error(obj_name, str(exc))
                results.append(
                    ModelApplyResult(
                        obj_name=obj_name,
                        status="failed",
                        skipped_slots=[],
                        uv_fallback_used=False,
                        error_message=str(exc),
                    )
                )
                continue

            results.append(apply_result)
            if apply_result.status == "success":
                success += 1
            elif apply_result.status == "skipped":
                skipped += 1
            else:
                failed += 1

        return BatchReport(
            batch_id=batch_id,
            total=total,
            success_count=success,
            skipped_count=skipped,
            failed_count=failed,
            results=results,
        )

    @staticmethod
    def collect_model_files(input_path: str) -> list[str]:
        return collect_model_files(input_path)
