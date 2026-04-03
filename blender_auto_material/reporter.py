from __future__ import annotations

import sys

from .models import BatchReport, IncompatibleNodeInfo


def _write(stream, text: str) -> None:
    try:
        stream.write(text)
    except UnicodeEncodeError:
        encoded = text.encode("utf-8", errors="replace")
        if hasattr(stream, "buffer"):
            stream.buffer.write(encoded)
        else:
            stream.write(text.encode("utf-8", errors="replace").decode("ascii", errors="replace"))


class CLIReporter:
    def report_progress(self, current: int, total: int, obj_name: str) -> None:
        _write(sys.stdout, f"[进度] ({current}/{total}) {obj_name}\n")
        sys.stdout.flush()

    def report_batch_summary(self, report: BatchReport) -> None:
        _write(
            sys.stdout,
            f"[汇总] total={report.total}, success={report.success_count}, "
            f"skipped={report.skipped_count}, failed={report.failed_count}\n",
        )
        sys.stdout.flush()

    def report_incompatible_nodes(self, nodes: list[IncompatibleNodeInfo]) -> None:
        if not nodes:
            _write(sys.stdout, "[GLB检查] 无不兼容节点\n")
        else:
            _write(sys.stdout, f"[GLB检查] 检测到 {len(nodes)} 个不兼容节点\n")
            for node in nodes:
                _write(
                    sys.stdout,
                    f"- {node.obj_name}/{node.material_name}: {node.node_name} ({node.node_type})\n",
                )
        sys.stdout.flush()

    def report_error(self, message: str) -> None:
        _write(sys.stderr, f"[错误] {message}\n")
        sys.stderr.flush()
