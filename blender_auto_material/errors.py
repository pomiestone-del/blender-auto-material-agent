from __future__ import annotations

class BlenderAutoMaterialError(Exception):
    """Base exception for all agent failures."""


class SampleHasNoMaterialError(BlenderAutoMaterialError):
    """Sample model does not contain material slots."""


class RuleFormatError(BlenderAutoMaterialError):
    """Material rule JSON format is invalid."""


class TextureConversionError(BlenderAutoMaterialError):
    """Normal map conversion failed."""


class InputPathError(BlenderAutoMaterialError):
    """Input path is missing or inaccessible."""


class ExportError(BlenderAutoMaterialError):
    """GLB export failed and may require restore."""

    def __init__(self, message: str, backup_ids: list[str] | None = None):
        super().__init__(message)
        self.backup_ids = backup_ids or []
