from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

from .errors import InputPathError
from .models import CLIArgs, NormalConvertMode


def _as_normal_mode(value: str | None) -> NormalConvertMode | None:
    if value is None:
        return None
    return NormalConvertMode(value)


def parse_args(argv: list[str]) -> CLIArgs:
    parser = argparse.ArgumentParser(description="Blender Auto Material Agent")
    parser.add_argument("--sample")
    parser.add_argument("--input", nargs="+", dest="input_paths")
    parser.add_argument("--output", dest="output_dir")
    parser.add_argument("--rule", dest="rule_file")
    parser.add_argument("--save-rule", dest="save_rule_file")
    parser.add_argument("--normal-format", choices=[m.value for m in NormalConvertMode])
    parser.add_argument("--glb", dest="export_glb", action="store_true")
    parser.add_argument("--log-file", dest="log_file")
    parser.add_argument("--config")
    parser.add_argument("--semantic-match", dest="use_semantic_match", action="store_true")

    ns = parser.parse_args(argv)
    config = ConfigLoader.load(ns.config) if ns.config else {}
    cli = CLIArgs(
        sample=ns.sample or "",
        input_paths=ns.input_paths or [],
        output_dir=ns.output_dir or "",
        rule_file=ns.rule_file,
        save_rule_file=ns.save_rule_file,
        normal_format=_as_normal_mode(ns.normal_format),
        export_glb=bool(ns.export_glb),
        log_file=ns.log_file,
        use_semantic_match=bool(ns.use_semantic_match),
    )
    merged = ConfigLoader.merge(config, cli)

    if not merged.sample:
        parser.error("--sample is required")
    if not merged.input_paths:
        parser.error("--input is required")
    if not merged.output_dir:
        parser.error("--output is required")
    return merged


class ConfigLoader:
    @staticmethod
    def load(config_path: str) -> dict:
        path = Path(config_path)
        if not path.exists():
            raise InputPathError(f"Config file does not exist: {config_path}")
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def merge(config: dict, cli_args: CLIArgs) -> CLIArgs:
        merged = replace(
            cli_args,
            sample=cli_args.sample or config.get("sample", ""),
            input_paths=cli_args.input_paths or config.get("input_paths", []),
            output_dir=cli_args.output_dir or config.get("output_dir", ""),
            rule_file=cli_args.rule_file or config.get("rule_file"),
            save_rule_file=cli_args.save_rule_file or config.get("save_rule_file"),
            normal_format=cli_args.normal_format
            or _as_normal_mode(config.get("normal_format"))
            if config.get("normal_format")
            else cli_args.normal_format,
            export_glb=cli_args.export_glb or bool(config.get("export_glb", False)),
            log_file=cli_args.log_file or config.get("log_file"),
            use_semantic_match=cli_args.use_semantic_match or bool(config.get("use_semantic_match", False)),
        )
        return merged
