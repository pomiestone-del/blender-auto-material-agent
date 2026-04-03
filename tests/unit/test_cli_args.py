import json

from blender_auto_material.cli import parse_args
from blender_auto_material.models import NormalConvertMode


def test_parse_args_basic():
    args = parse_args(
        ["--sample", "a.blend", "--input", "x", "y", "--output", "out", "--normal-format", "auto"]
    )
    assert args.sample == "a.blend"
    assert args.input_paths == ["x", "y"]
    assert args.output_dir == "out"
    assert args.normal_format == NormalConvertMode.AUTO


def test_config_merge_cli_precedence(tmp_path):
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            {
                "sample": "config.blend",
                "input_paths": ["from_config"],
                "output_dir": "out_config",
                "normal_format": "directx-to-opengl",
            }
        ),
        encoding="utf-8",
    )
    args = parse_args(
        [
            "--config",
            str(config),
            "--sample",
            "cli.blend",
            "--input",
            "from_cli",
            "--output",
            "out_cli",
        ]
    )
    assert args.sample == "cli.blend"
    assert args.input_paths == ["from_cli"]
    assert args.output_dir == "out_cli"
