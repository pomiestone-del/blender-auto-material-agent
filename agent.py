from __future__ import annotations

import json
from pathlib import Path
import sys

from blender_auto_material.batch_processor import BatchProcessor
from blender_auto_material.blender_adapter import BpyBlenderSceneAdapter
from blender_auto_material.cli import parse_args
from blender_auto_material.errors import BlenderAutoMaterialError
from blender_auto_material.logger import Logger
from blender_auto_material.models import AnalysisResult, MaterialSlotData
from blender_auto_material.reporter import CLIReporter
from blender_auto_material.rule_extractor import RuleExtractor
from blender_auto_material.rule_io import load_rule, save_rule
from blender_auto_material.sample_analyzer import SampleAnalyzer
from blender_auto_material.snapshot_manager import SnapshotManager


def _extract_sample_slots(adapter: BpyBlenderSceneAdapter, sample_path: str) -> list[MaterialSlotData]:
    """
    Minimal sample extraction strategy for v1:
    capture object material slot names and material names from the sample file.
    """
    try:
        import bpy  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("bpy is required for sample extraction.") from exc

    adapter._load_file(sample_path)
    slots: list[MaterialSlotData] = []
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        uv_name = obj.data.uv_layers[0].name if obj.data.uv_layers else "UVMap"
        for idx, mat in enumerate(obj.data.materials):
            if mat is None:
                continue
            slots.append(
                MaterialSlotData(
                    slot_index=idx,
                    slot_name=f"{obj.name}_slot_{idx}",
                    material_name=mat.name,
                    texture_paths=[],
                    uv_map_name=uv_name,
                )
            )
    return slots


def _split_blender_argv(argv: list[str]) -> list[str]:
    if "--" not in argv:
        return []
    idx = argv.index("--")
    return argv[idx + 1 :]


def main() -> int:
    reporter = CLIReporter()
    cli_argv = _split_blender_argv(sys.argv)
    try:
        args = parse_args(cli_argv)
        logger = Logger(log_file=args.log_file)
        adapter = BpyBlenderSceneAdapter()
        snapshot_manager = SnapshotManager(adapter=adapter)

        if args.rule_file:
            rule = load_rule(args.rule_file)
            logger.info("rule", f"Loaded rule from {args.rule_file}")
        else:
            slots = _extract_sample_slots(adapter, args.sample)
            analyzer = SampleAnalyzer()
            analysis = analyzer.analyze_file(args.sample, slots=slots)
            rule = RuleExtractor().extract(analysis, use_semantic_match=args.use_semantic_match)
            logger.info("rule", "Extracted rule from sample model")

        if args.save_rule_file:
            save_rule(rule, args.save_rule_file)
            logger.info("rule", f"Saved extracted rule to {args.save_rule_file}")

        processor = BatchProcessor(
            rule=rule,
            snapshot_manager=snapshot_manager,
            logger=logger,
            adapter=adapter,
            progress_callback=reporter.report_progress,
        )
        report = processor.execute(
            input_paths=args.input_paths,
            output_dir=args.output_dir,
            export_glb=args.export_glb,
        )
        reporter.report_batch_summary(report)
        return 0 if report.failed_count == 0 else 2
    except BlenderAutoMaterialError as exc:
        reporter.report_error(str(exc))
        return 1
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        reporter.report_error(f"Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
