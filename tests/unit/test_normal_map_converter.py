import numpy as np

from blender_auto_material.normal_map_converter import NormalMapConverter


def test_invert_g_channel_roundtrip():
    converter = NormalMapConverter()
    pixels = np.random.rand(8, 8, 4).astype(np.float32)
    twice = converter.invert_g_channel(converter.invert_g_channel(pixels))
    assert np.allclose(twice, pixels)
