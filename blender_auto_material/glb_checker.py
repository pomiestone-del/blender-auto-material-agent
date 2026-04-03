from __future__ import annotations

from .adapters import BlenderSceneAdapter
from .models import IncompatibleNodeInfo


class GLBCompatibilityChecker:
    INCOMPATIBLE_NODE_TYPES = [
        "ShaderNodeGroup",
        "ShaderNodeSubsurfaceScattering",
        "ShaderNodeBsdfAnisotropic",
        "ShaderNodeBsdfVelvet",
        "ShaderNodeBsdfHair",
        "ShaderNodeBsdfHairPrincipled",
    ]

    def __init__(self, adapter: BlenderSceneAdapter):
        self._adapter = adapter

    def scan(self, target_names: list[str]) -> list[IncompatibleNodeInfo]:
        return self._adapter.scan_incompatible_nodes(target_names)
