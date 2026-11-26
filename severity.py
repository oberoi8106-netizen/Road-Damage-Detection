
def calculate_severity(result):
    """
    Estimate visible road damage severity using YOLO detections.

    This is a rule-based project estimate, not a measurement
    of actual pothole depth or structural road condition.
    """

    image_height, image_width = result.orig_shape
    image_area = image_height * image_width

    damage_count = 0
    total_damage_area = 0

    for box in result.boxes:
        class_id = int(box.cls.item())
        damage_type = result.names[class_id]

        # Manholes are not automatically considered road damage.
        if damage_type not in {"Cracks", "Potholes"}:
            continue

        damage_count += 1

        x1, y1, x2, y2 = box.xyxy[0].tolist()

        box_area = max(0, x2 - x1) * max(0, y2 - y1)

        total_damage_area += box_area

    if damage_count == 0:
        return {
            "level": "No damage detected",
            "count": 0,
            "coverage": 0
        }

    # Bounding-box coverage is only a visual proxy.
    coverage = min(
        (total_damage_area / image_area) * 100,
        100
    )

    if damage_count >= 5 or coverage >= 20:
        level = "High"

    elif damage_count >= 2 or coverage >= 8:
        level = "Medium"

    else:
        level = "Low"

    return {
        "level": level,
        "count": damage_count,
        "coverage": round(coverage, 2)
    }
