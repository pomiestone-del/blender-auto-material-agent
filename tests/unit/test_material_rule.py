from blender_auto_material.models import MaterialRule, SlotRule


def test_material_rule_roundtrip():
    rule = MaterialRule(
        version="1.0",
        source_model="SampleA",
        created_at="2026-01-01T00:00:00Z",
        use_semantic_match=True,
        slots=[
            SlotRule(
                slot_index=0,
                slot_name="Body",
                material_name="M_Body",
                texture_paths=["/tmp/body_basecolor.png", "/tmp/body_normal.png"],
                uv_map_name="UVMap",
                is_normal_map=[False, True],
            )
        ],
    )
    assert MaterialRule.from_dict(rule.to_dict()) == rule
