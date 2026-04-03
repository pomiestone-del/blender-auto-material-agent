from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Literal


class NormalConvertMode(Enum):
    DIRECTX_TO_OPENGL = "directx-to-opengl"
    OPENGL_TO_DIRECTX = "opengl-to-directx"
    AUTO = "auto"


class NormalFormat(Enum):
    DIRECTX = "directx"
    OPENGL = "opengl"


@dataclass
class CLIArgs:
    sample: str
    input_paths: list[str]
    output_dir: str
    rule_file: str | None = None
    save_rule_file: str | None = None
    normal_format: NormalConvertMode | None = None
    export_glb: bool = False
    log_file: str | None = None
    use_semantic_match: bool = False


@dataclass
class SlotRule:
    slot_index: int
    slot_name: str
    material_name: str
    texture_paths: list[str]
    uv_map_name: str
    is_normal_map: list[bool]


@dataclass
class MaterialRule:
    version: str
    source_model: str
    created_at: str
    use_semantic_match: bool
    slots: list[SlotRule]

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "MaterialRule":
        slots = [SlotRule(**slot) for slot in data.get("slots", [])]
        return cls(
            version=data["version"],
            source_model=data["source_model"],
            created_at=data["created_at"],
            use_semantic_match=bool(data.get("use_semantic_match", False)),
            slots=slots,
        )

    @classmethod
    def create(cls, source_model: str, use_semantic_match: bool, slots: list[SlotRule]) -> "MaterialRule":
        return cls(
            version="1.0",
            source_model=source_model,
            created_at=datetime.now(timezone.utc).isoformat(),
            use_semantic_match=use_semantic_match,
            slots=slots,
        )


@dataclass
class MaterialSlotData:
    slot_index: int
    slot_name: str
    material_name: str
    texture_paths: list[str]
    uv_map_name: str


@dataclass
class AnalysisResult:
    source_model: str
    slots: list[MaterialSlotData]


@dataclass
class SlotSnapshot:
    slot_index: int
    material_name: str | None
    node_tree_data: dict | None


@dataclass
class ModelSnapshot:
    obj_name: str
    slots: list[SlotSnapshot]


@dataclass
class Snapshot:
    batch_id: str
    created_at: str
    models: list[ModelSnapshot]


@dataclass
class ModelApplyResult:
    obj_name: str
    status: Literal["success", "skipped", "failed"]
    skipped_slots: list[int]
    uv_fallback_used: bool
    error_message: str | None = None


@dataclass
class BatchReport:
    batch_id: str
    total: int
    success_count: int
    skipped_count: int
    failed_count: int
    results: list[ModelApplyResult]


@dataclass
class IncompatibleNodeInfo:
    obj_name: str
    material_name: str
    node_name: str
    node_type: str
    can_auto_convert: bool
    skip_reason: str | None = None


@dataclass
class LogEntry:
    timestamp: str
    level: Literal["INFO", "WARN", "ERROR"]
    obj_name: str
    message: str


@dataclass
class NormalFormatDetection:
    detected_format: NormalFormat
    confidence: float
    g_channel_mean: float
