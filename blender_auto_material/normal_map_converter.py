from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from .errors import TextureConversionError
from .models import NormalFormat, NormalFormatDetection


@dataclass
class ConversionResult:
    output_path: str
    changed: bool


class NormalMapConverter:
    def convert(
        self,
        image_path: str,
        src_format: NormalFormat,
        dst_format: NormalFormat,
        output_dir: str | None = None,
    ) -> ConversionResult:
        src = Path(image_path)
        if not src.exists():
            raise TextureConversionError(f"Normal map does not exist: {image_path}")

        out_dir = Path(output_dir) if output_dir else src.parent
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"{src.stem}_converted{src.suffix}"

        if src_format == dst_format:
            img = Image.open(src).convert("RGBA")
            img.save(out)
            return ConversionResult(output_path=str(out), changed=False)

        img = Image.open(src).convert("RGBA")
        pixels = np.asarray(img, dtype=np.float32) / 255.0
        converted = self.invert_g_channel(pixels)
        out_u8 = np.clip(converted * 255.0, 0, 255).astype(np.uint8)
        Image.fromarray(out_u8, mode="RGBA").save(out)
        return ConversionResult(output_path=str(out), changed=True)

    def invert_g_channel(self, pixels: np.ndarray) -> np.ndarray:
        if pixels.ndim != 3 or pixels.shape[-1] < 3:
            raise TextureConversionError("Expected HxWxC pixels with at least 3 channels.")
        result = pixels.copy()
        result[:, :, 1] = 1.0 - pixels[:, :, 1]
        return result

    def detect_format(self, image_path: str) -> NormalFormatDetection:
        src = Path(image_path)
        if not src.exists():
            raise TextureConversionError(f"Normal map does not exist: {image_path}")
        img = Image.open(src).convert("RGBA")
        pixels = np.asarray(img, dtype=np.float32) / 255.0
        g_mean = float(pixels[:, :, 1].mean())
        if g_mean > 0.5:
            confidence = min((g_mean - 0.5) * 2.0, 1.0)
            return NormalFormatDetection(NormalFormat.OPENGL, confidence, g_mean)
        confidence = min((0.5 - g_mean) * 2.0, 1.0)
        return NormalFormatDetection(NormalFormat.DIRECTX, confidence, g_mean)
