from blender_auto_material.logger import Logger


def test_logger_collects_entries():
    logger = Logger()
    logger.info("Cube", "ok")
    rows = logger.get_entries()
    assert len(rows) == 1
    assert rows[0].level == "INFO"
    assert rows[0].obj_name == "Cube"
