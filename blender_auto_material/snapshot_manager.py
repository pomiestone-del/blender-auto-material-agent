from __future__ import annotations

from .adapters import BlenderSceneAdapter
from .models import Snapshot


class SnapshotManager:
    def __init__(self, adapter: BlenderSceneAdapter):
        self._adapter = adapter

    def take_snapshot(self, obj_names: list[str]) -> Snapshot:
        return self._adapter.take_snapshot(obj_names)

    def restore(self, snapshot: Snapshot) -> dict:
        return self._adapter.restore_snapshot(snapshot)
