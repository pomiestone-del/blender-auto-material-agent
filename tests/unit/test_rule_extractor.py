from blender_auto_material.rule_extractor import RuleExtractor, slot_similarity
from blender_auto_material.models import SlotRule


def test_slot_similarity_reflexive():
    assert slot_similarity("Body_Main", "Body_Main") == 1.0


def test_match_slots_semantic_with_fallback():
    extractor = RuleExtractor()
    rule_slots = [
        SlotRule(0, "Body", "M_Body", [], "UVMap", []),
        SlotRule(1, "Hair", "M_Hair", [], "UVMap", []),
    ]
    target_slots = ["body_geo", "head_hair"]
    mapping = extractor.match_slots_semantic(rule_slots, target_slots, threshold=0.1)
    assert mapping[0] == 0
    assert mapping[1] == 1
